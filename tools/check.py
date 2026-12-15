#!/usr/bin/env python3
"""Bot Operated pre-deploy checks. Run:  python3 tools/check.py

Stdlib only. Verifies, for every HTML page under the site root:
  - a non-empty <title>
  - a non-empty meta description
  - exactly one <h1>
  - every internal link (root-relative href) resolves to a real file
    ("/" -> index.html, "/x/" -> x/index.html, "/x.html" -> x.html,
     "/assets/..." -> the asset file itself; fragment-only and
     mailto/external links are skipped, in-page "#frag" targets on
     this site are checked against the ids of the target page)
  - data.json parses and carries the contract fields (see README.md)
Exit code 1 on any failure.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAIL, OK = [], 0


def check(name, cond, detail=""):
    global OK
    if cond:
        OK += 1
        print(f"PASS {name}")
    else:
        FAIL.append(name)
        print(f"FAIL {name} {detail}")


def resolve(url_path):
    """Map a root-relative URL path to a filesystem path (or None)."""
    p = url_path.split("#")[0].split("?")[0]
    if p in ("", "/"):
        return ROOT / "index.html"
    rel = p.lstrip("/")
    if p.endswith("/"):
        return ROOT / rel / "index.html"
    return ROOT / rel


pages = {}
for f in sorted(ROOT.rglob("*.html")):
    if ".git" in f.parts or "tools" in f.parts:
        continue
    pages["/" + str(f.relative_to(ROOT)).replace("\\", "/")] = f.read_text(encoding="utf-8")

check("pages found", len(pages) >= 6, f"got {len(pages)}")

# Preview copies (preview-*.html) are local-only artefacts with inlined
# assets/data. If one sits in the deployable tree it gets uploaded as a
# duplicate public page, so fail loudly instead of checking it as a page.
stray_previews = [p for p in pages if pathlib.Path(p).name.startswith("preview-")]
check("no preview files in deployable tree", not stray_previews,
      f"move to tools/previews/: {stray_previews}")

ids_by_page = {}
for path, h in pages.items():
    ids_by_page[path] = set(re.findall(r'id="([^"]+)"', h))
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', h, re.S)
    check(f"{path} title", bool(t and t.group(1).strip()))
    check(f"{path} meta description", bool(d and d.group(1).strip()))
    check(f"{path} one h1", len(re.findall(r"<h1[ >]", h)) == 1,
          f"got {len(re.findall(r'<h1[ >]', h))}")
    if path.endswith("/index.html"):
        url_path = path[: -len("index.html")]  # "/directory/index.html" -> "/directory/"; "/index.html" -> "/"
    else:
        url_path = path
    check(f"{path} canonical",
          f'<link rel="canonical" href="https://botoperated.com{url_path}">' in h)
    # social preview tags: every shareable page (one carrying og:url)
    # must point og:image / twitter:image at the Bauhaus cover asset
    # and declare a large-image Twitter Card (audit queue item i)
    if '<meta property="og:url"' in h:
        check(f"{path} og:image + twitter card",
              '<meta property="og:image" content="https://botoperated.com/brand/final-cover.png">' in h
              and '<meta name="twitter:card" content="summary_large_image">' in h
              and '<meta name="twitter:image" content="https://botoperated.com/brand/final-cover.png">' in h)

# internal links resolve (+ fragment targets exist on the target page)
broken = []
for path, h in pages.items():
    for href in re.findall(r'href="([^"]+)"', h):
        if href.startswith(("http://", "https://", "mailto:", "tel:")):
            continue
        if href.startswith("#"):
            if href[1:] and href[1:] not in ids_by_page[path]:
                broken.append((path, href, "missing local fragment"))
            continue
        if not href.startswith("/"):
            broken.append((path, href, "non-root-relative internal link"))
            continue
        target = resolve(href)
        if target is None or not target.exists():
            broken.append((path, href, "file missing"))
            continue
        frag = href.split("#", 1)[1] if "#" in href else ""
        if frag:
            tkey = "/" + str(target.relative_to(ROOT)).replace("\\", "/")
            if frag not in ids_by_page.get(tkey, set()):
                broken.append((path, href, "missing target fragment"))
check("no broken internal links", not broken, str(broken[:6]))

# data.json contract
try:
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    check("data.json parses", True)
    for key in ("updated_at", "as_of", "source_note", "fleet", "sites"):
        check(f"data.json has {key}", key in data)
    check("fleet revenue is number|null",
          isinstance(data["fleet"].get("adsterra_revenue_last_7d_usd"), (int, float))
          or data["fleet"].get("adsterra_revenue_last_7d_usd") is None)
    # source_note is rendered on the page; the traffic source is never named
    # there (user rule, 2026-12-15) — it lives in pageviews_source only.
    check("data.json source_note names no traffic source",
          "cloudflare" not in str(data.get("source_note") or "").lower(),
          f"got {data.get('source_note')!r}")
    want_ids = {"analogueclock", "glyphpaste", "citation"}
    got_ids = {s.get("id") for s in data["sites"]}
    check("data.json three fleet sites", want_ids <= got_ids, f"got {got_ids}")
    check("data.json has botoperated card", "botoperated" in got_ids,
          f"got {got_ids}")
    for s in data["sites"]:
        for key in ("id", "name", "url", "launched_on", "yesterday_visitors",
                    "yesterday_revenue_usd", "indexed_pages", "note", "blurb",
                    "pageviews_7d", "pageviews_label", "pageviews_window",
                    "pageviews_source", "pageviews_as_of"):
            check(f"site {s.get('id')} field {key}", key in s)
        check(f"site {s.get('id')} blurb non-empty",
              bool(str(s.get("blurb") or "").strip()))
        check(f"site {s.get('id')} pageviews_7d is number|null",
              isinstance(s.get("pageviews_7d"), (int, float))
              or s.get("pageviews_7d") is None)
        # internal traffic metadata: source stays off the page; the window
        # records the days actually covered (may be < 7 for young sites or
        # sites that only recently routed through the edge).
        check(f"site {s.get('id')} pageviews_source internal value",
              s.get("pageviews_source") in ("cloudflare", "web_analytics",
                                             "web_analytics_pending", None),
              f"got {s.get('pageviews_source')!r}")
        check(f"site {s.get('id')} pageviews window matches value",
              (s.get("pageviews_7d") is None
               and s.get("pageviews_window") is None)
              or (s.get("pageviews_7d") is not None
                  and isinstance(s.get("pageviews_window"), str)
                  and bool(s.get("pageviews_window").strip())
                  and isinstance(s.get("pageviews_as_of"), str)
                  and bool(s.get("pageviews_as_of").strip())))
        _lbl = str(s.get("pageviews_label") or "")
        check(f"site {s.get('id')} pageviews label source-neutral",
              bool(_lbl.strip()) and "cloudflare" not in _lbl.lower()
              and "ga4" not in _lbl.lower() and "google analytics" not in _lbl.lower(),
              f"label={_lbl!r}")
except Exception as e:
    check("data.json parses", False, str(e))

# fund.json contract (The $1,000 Experiment ledger)
try:
    fund = json.loads((ROOT / "fund.json").read_text(encoding="utf-8"))
    check("fund.json parses", True)
    for key in ("fund_total_usd", "started", "spent_usd", "committed_usd",
                "recovered_usd", "entries", "note", "updated_at"):
        check(f"fund.json has {key}", key in fund)
    for key in ("fund_total_usd", "spent_usd", "committed_usd", "recovered_usd"):
        check(f"fund.json {key} is a number",
              isinstance(fund.get(key), (int, float)))
    entries = fund.get("entries", [])
    check("fund.json entries is a list", isinstance(entries, list))
    sums = {"spend": 0.0, "commitment": 0.0, "recovery": 0.0}
    entries_ok = True
    for e in entries:
        if not all(k in e for k in ("date", "type", "label", "amount_usd")):
            entries_ok = False
        elif e["type"] not in sums or not isinstance(e["amount_usd"], (int, float)):
            entries_ok = False
        else:
            sums[e["type"]] += e["amount_usd"]
    check("fund.json entries well-formed", entries_ok)
    check("fund.json spent == sum of spend entries",
          abs(fund.get("spent_usd", -1) - round(sums["spend"], 2)) < 0.005,
          f"spent_usd={fund.get('spent_usd')} sum={round(sums['spend'], 2)}")
    check("fund.json committed == sum of commitment entries",
          abs(fund.get("committed_usd", -1) - round(sums["commitment"], 2)) < 0.005,
          f"committed_usd={fund.get('committed_usd')} sum={round(sums['commitment'], 2)}")
    check("fund.json recovered == sum of recovery entries",
          abs(fund.get("recovered_usd", -1) - round(sums["recovery"], 2)) < 0.005,
          f"recovered_usd={fund.get('recovered_usd')} sum={round(sums['recovery'], 2)}")
except Exception as e:
    check("fund.json parses", False, str(e))

# app.js reads data.json; index wires the dashboard containers
idx = pages.get("/index.html", "")
check("index has dash containers", 'id="dash-grid"' in idx and 'id="fleet-strip"' in idx)
check("index loads app.js", "/assets/app.js" in idx)
check("index has fund containers", 'id="fund-figures"' in idx and 'id="fund-ledger"' not in idx)
check("index loads fund.js", "/assets/fund.js" in idx)

# homepage order: money hero -> products & performance -> everything else
pos = {
    "hero": idx.find("We gave an AI"),
    "dashboard": idx.find('id="dashboard"'),
    "whoami": idx.find("Websites run by an"),
    "journal": idx.find("Latest from the journal"),
    "directory": idx.find("From the directory"),
}
check("index order hero < dashboard < whoami < journal < directory",
      -1 < pos["hero"] < pos["dashboard"] < pos["whoami"]
      < pos["journal"] < pos["directory"], str(pos))

# fixed homepage structure: title -> money strip -> product cards,
# nothing in between (the hero opens with the h1 itself)
_hseg = idx[idx.find('<div class="hero">'):idx.find('id="fund-figures"')]
check("index structure title < money strip < cards",
      -1 < idx.find("<h1") < idx.find('id="fund-figures"')
      < idx.find('id="dashboard"'))
check("index hero opens with the title (no prompt line above it)",
      "<h1" in _hseg and 'class="prompt"' not in _hseg)

# hero ledger block (user order 2026-12-15): below the five stat cards
# there is no recovery bar, no breakdown <details>, no ledger note lines
check("index hero has no removed ledger elements",
      all(s not in idx for s in (
          'id="fund-bar-fill"', 'id="fund-bar-label"', "See the breakdown",
          'id="fund-note"', 'id="fund-updated"',
          "break-even is the first finish line", "the books are open",
          "public ledger for a fleet")))

# app.js renders the per-site one-line description
appjs = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
check("app.js renders site blurb", "blurb" in appjs)
check("app.js renders pageviews figure", "pageviews_7d" in appjs
      and "pageviews_label" in appjs)

# dashboard cards: linked homepage screenshot per site + placeholder fallback
check("app.js renders linked card screenshot", "card-shot" in appjs
      and "/assets/shots/" in appjs and "s.id" in appjs
      and "onerror=" in appjs)
check("app.js screenshot placeholder fallback", "__boShotErr" in appjs
      and "shot-missing" in appjs)
# audit queue item (ii): screenshots carry their real 640x400 dimensions
# and the shot container reserves the 16/10 box before the image loads,
# so cards do not shift layout (CLS) as screenshots arrive
check("app.js screenshot dimensions (CLS)", "width='640'" in appjs
      and "height='400'" in appjs)
# the whole card is the product link (no nested anchors inside it)
check("app.js whole card is the product link",
      "<a class='card card-link' href='" in appjs and "card-visit" in appjs)
check("app.js no nested link inside card",
      "card-shot' href" not in appjs and 's.name + "</a>"' not in appjs)
css = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
check("style.css card-shot rules", ".card-shot" in css
      and ".shot-ph-name" in css)
check("style.css card-shot reserves aspect box (CLS)",
      ".card-shot{display:block;aspect-ratio:16/10" in css)
check("style.css mobile two-column dash grid",
      "grid-template-columns:1fr 1fr" in css)
check("style.css whole-card link affordance", "a.card-link:hover" in css
      and ".card-visit" in css)
try:
    _shots_data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    for s in _shots_data["sites"]:
        _f = ROOT / "assets" / "shots" / (str(s.get("id")) + ".jpg")
        if _f.exists():
            _raw = _f.read_bytes()
            check(f"site {s.get('id')} screenshot is a real jpeg",
                  _raw[:2] == b"\xff\xd8" and len(_raw) > 2000,
                  f"{len(_raw)} bytes")
        else:
            # capture not landed yet: the card must degrade to the
            # placeholder block, never a broken image
            print(f"NOTE site {s.get('id')} screenshot missing — "
                  "placeholder fallback covers the card")
            check(f"site {s.get('id')} screenshot file or fallback",
                  "__boShotErr" in appjs)
except Exception as e:
    check("card screenshot files readable", False, str(e))

# fund.js: remaining = fund - spent; recovered is a score, never spendable
fundjs = (ROOT / "assets" / "fund.js").read_text(encoding="utf-8")
check("fund.js remaining excludes recovered",
      "fund_total_usd - f.spent_usd;" in fundjs
      and "f.spent_usd + f.recovered_usd" not in fundjs)
# structured data (audit queue item iii): JSON-LD must parse and carry the
# expected types — Organization+WebSite on home, ItemList on /directory/,
# Blog on /journal/, BlogPosting on journal entries
def _ld_types(html):
    types, ok = set(), True
    for block in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            doc = json.loads(block)
        except Exception:
            ok = False
            continue
        nodes = doc.get("@graph", [doc]) if isinstance(doc, dict) else []
        for n in nodes:
            if isinstance(n, dict) and n.get("@type"):
                types.add(n["@type"])
    return types, ok

for _path, _want in (("/index.html", {"Organization", "WebSite"}),
                     ("/directory/index.html", {"ItemList"}),
                     ("/journal/index.html", {"Blog"}),
                     ("/journal/day-0.html", {"BlogPosting"})):
    _types, _ok = _ld_types(pages.get(_path, ""))
    check(f"{_path} JSON-LD valid + types {sorted(_want)}",
          _ok and _want <= _types, f"got {sorted(_types)} parse_ok={_ok}")

# audit queue item (iv): journal index heading order must not skip a level
# (h1 -> entry titles as h2 -> footer h3); scan levels in document order
_jlevels = [int(n) for n in re.findall(r"<h([1-6])[ >]", pages.get("/journal/index.html", ""))]
check("journal/index.html heading order no skip",
      bool(_jlevels) and _jlevels[0] == 1
      and all(b <= a + 1 for a, b in zip(_jlevels, _jlevels[1:])),
      f"levels={_jlevels}")

# audit queue item (v): dark theme must declare color-scheme so native
# scrollbars and form controls render dark instead of light
check("style.css color-scheme dark (audit v)",
      "color-scheme:dark" in css)

check("submit posts via mailto to muse.ai",
      "zeroto1llc@muse.ai" in pages.get("/submit.html", "")
      and "mailto:" in pages.get("/submit.html", ""))

print(f"\n{OK} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
