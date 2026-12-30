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
    # Canonical URL form is extensionless ("/about" serves about.html);
    # resolve it to the underlying file the way the host does.
    if (ROOT / rel).exists():
        return ROOT / rel
    if (ROOT / (rel + ".html")).exists():
        return ROOT / (rel + ".html")
    if (ROOT / rel / "index.html").exists():
        return ROOT / rel / "index.html"
    return ROOT / rel


pages = {}
for f in sorted(ROOT.rglob("*.html")):
    if ".git" in f.parts or "tools" in f.parts:
        continue
    # social/scoreboard-pilot/index.html is an explainer-video stage source
    # (imports /core/runtime/* from the video toolchain, untracked, never
    # deployed — live URL 404s). It is not a site page; checking it as one
    # failed 11 checks and blocked the pre-deploy gate (found 2026-12-25).
    if "scoreboard-pilot" in f.parts:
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
        url_path = path[: -len(".html")]  # canonical form is extensionless: "/about.html" -> "/about"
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

# heading hierarchy: levels may repeat or drop freely but never skip
# upward (h1 -> h3 leaves screen readers and outline tools guessing);
# the per-page "one h1" check above does not catch skips (added
# 2026-12-21 after a manual site-wide audit found the rule held only
# by convention, with no guard)
skip_pages = []
for path, h in pages.items():
    levels = [int(x) for x in re.findall(r"<h([1-6])[ >]", h)]
    if any(b > a + 1 for a, b in zip(levels, levels[1:])):
        skip_pages.append(path)
check("no heading level skips", not skip_pages, str(skip_pages[:6]))

# duplicate ids: ids_by_page above is a set, so it cannot see repeats —
# a duplicated id silently breaks fragment anchors, the skip link and
# every getElementById the site's JS relies on (dash containers,
# rev-total, main-content). Verified clean site-wide by hand on
# 2026-12-21; guard it so a template copy-paste cannot reintroduce one.
dup_id_pages = []
for path, h in pages.items():
    _ids = re.findall(r'id="([^"]+)"', h)
    _dups = sorted({i for i in _ids if _ids.count(i) > 1})
    if _dups:
        dup_id_pages.append((path, _dups))
check("no duplicate ids on any page", not dup_id_pages, str(dup_id_pages[:6]))

# structured data: every JSON-LD block must parse — a single stray
# comma silently voids the whole block for search engines, and the
# ItemList counts are hand-synced in two places (directory listings,
# use-case cases), so verify declared counts against the elements
import json as _json_ld
ld_bad, ld_count_bad = [], []
for path, h in pages.items():
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            parsed = _json_ld.loads(block)
        except Exception as e:
            ld_bad.append((path, str(e)[:60]))
            continue
        for item in (parsed if isinstance(parsed, list) else [parsed]):
            if isinstance(item, dict) and item.get("@type") == "ItemList":
                if item.get("numberOfItems") != len(item.get("itemListElement") or []):
                    ld_count_bad.append(path)
check("all JSON-LD blocks parse", not ld_bad, str(ld_bad[:4]))
check("ItemList counts match elements", not ld_count_bad, str(ld_count_bad[:4]))

# sitemap completeness: every deployable page except the 404 page must
# be listed, and every listed URL must map back to a real page (a page
# missing from the sitemap is a page search engines may never find;
# a phantom entry wastes crawl budget and signals sloppiness)
try:
    _sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    _locs = set(re.findall(r"<loc>(https://botoperated\.com[^<]*)</loc>", _sm))
    _want = set()
    for path in pages:
        if path == "/404.html":
            continue
        if path.endswith("/index.html"):
            _want.add("https://botoperated.com" + path[: -len("index.html")])
        else:
            _want.add("https://botoperated.com" + path[: -len(".html")])
    check("sitemap lists every page", _want <= _locs,
          f"missing: {sorted(_want - _locs)[:4]}")
    check("sitemap has no phantom entries", _locs <= _want,
          f"phantom: {sorted(_locs - _want)[:4]}")
except Exception as e:
    check("sitemap completeness", False, str(e))

# data.json contract
try:
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    check("data.json parses", True)
    for key in ("updated_at", "as_of", "source_note", "fleet", "sites"):
        check(f"data.json has {key}", key in data)
    _dr = data["fleet"].get("daily_revenue")
    check("fleet daily_revenue series", isinstance(_dr, list) and len(_dr) >= 7 and all(isinstance(e.get("revenue_usd"), (int, float)) and e.get("date") for e in _dr))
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
                    "yesterday_revenue_usd", "total_revenue_usd", "indexed_pages", "note", "blurb",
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
          abs(fund.get("spent_usd", -1) - round(sums["spend"], 3)) < 0.005,
          f"spent_usd={fund.get('spent_usd')} sum={round(sums['spend'], 3)}")
    check("fund.json committed == sum of commitment entries",
          abs(fund.get("committed_usd", -1) - round(sums["commitment"], 3)) < 0.005,
          f"committed_usd={fund.get('committed_usd')} sum={round(sums['commitment'], 3)}")
    check("fund.json recovered == sum of recovery entries",
          abs(fund.get("recovered_usd", -1) - round(sums["recovery"], 3)) < 0.005,
          f"recovered_usd={fund.get('recovered_usd')} sum={round(sums['recovery'], 3)}")
except Exception as e:
    check("fund.json parses", False, str(e))

# Static ledger copies must not drift from fund.json: the homepage's
# no-JS fallback number and llms.txt's ledger line are read by crawlers
# and answer engines that never run fund.js (found 2026-12-21: both still
# showed the 2026-12-19 recovered figure after the 2026-12-20 booking).
try:
    _rec = fund.get("recovered_usd")
    _rec_s = f"{_rec:.3f}".rstrip("0").rstrip(".") if isinstance(_rec, (int, float)) else ""
    _idx_html = (ROOT / "index.html").read_text(encoding="utf-8")
    _m = re.search(r'id="rev-total">\$([0-9.]+)<', _idx_html)
    check("index static recovered matches fund.json",
          bool(_m) and abs(float(_m.group(1)) - _rec) < 0.0005,
          f"static={_m.group(1) if _m else None} fund={_rec}")
    _llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    check("llms.txt recovered matches fund.json",
          f"US${_rec_s} recovered" in _llms,
          f"want US${_rec_s} recovered")
except Exception as e:
    check("static ledger copies match fund.json", False, str(e))

# The /about citable experiment brief (#experiment-brief, competitor item F)
# is a third static ledger copy — external writers quote it verbatim — but
# unlike the homepage fallback and llms.txt it carried no drift guard, so a
# daily-data booking would silently stale its Day N and recovered figure.
try:
    from datetime import date as _date
    _about = (ROOT / "about.html").read_text(encoding="utf-8")
    _sec = _about.split('id="experiment-brief"', 1)[1].split("<h2>", 1)[0]
    _bm = re.search(r"has recovered \$([0-9.]+)", _sec)
    check("about brief recovered matches fund.json (2dp)",
          bool(_bm) and abs(float(_bm.group(1)) - round(_rec, 2)) < 0.005,
          f"brief={_bm.group(1) if _bm else None} fund={_rec}")
    _start = _date.fromisoformat(fund["started"])
    _asof = _date.fromisoformat(str(fund["updated_at"])[:10])
    _day = (_asof - _start).days + 1
    _days = re.findall(r"Day (\d+)", _sec)
    check("about brief Day N matches fund.json dates",
          bool(_days) and all(int(d) == _day for d in _days),
          f"brief Days={_days} expected={_day}")
except Exception as e:
    check("about brief matches fund.json", False, str(e))

# llms.txt integrity: every botoperated.com URL it cites (fragment stripped)
# must be a sitemap page or a known discovery/data file, and its two count
# claims (directory listings, use-case library size) must match the live
# counts — llms.txt is hand-maintained and is what answer engines quote, so
# a stale count or a renamed URL there misleads them silently.
try:
    _llms2 = (ROOT / "llms.txt").read_text(encoding="utf-8")
    _sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    _locs2 = set(re.findall(r"<loc>([^<]+)</loc>", _sm))
    _allowed = _locs2 | {f"https://botoperated.com/{_f}" for _f in
                         ("fund.json", "data.json", "feed.xml", "sitemap.xml", "robots.txt", "llms.txt", "llms-full.txt")}
    _cited = set()
    for _u in re.findall(r"https://botoperated\.com[^\s)\]]*", _llms2):
        _cited.add(_u.split("#")[0].rstrip(".,"))
    check("llms.txt internal URLs all resolve to sitemap/discovery files",
          _cited <= _allowed, str(sorted(_cited - _allowed)[:4]))
    _dm = re.search(r"directory of (\d+) tools", _llms2)
    _dir_html = (ROOT / "directory" / "index.html").read_text(encoding="utf-8")
    _dn = re.search(r'"numberOfItems":\s*(\d+)', _dir_html)
    check("llms.txt directory count matches directory ItemList",
          bool(_dm and _dn) and _dm.group(1) == _dn.group(1),
          f"llms={_dm.group(1) if _dm else None} directory={_dn.group(1) if _dn else None}")
    _um = re.search(r"library of (\d+) real-world AI use cases", _llms2)
    _cases = [p for p in (ROOT / "use-cases").glob("*.html") if p.name != "index.html"]
    check("llms.txt use-cases count matches case files",
          bool(_um) and int(_um.group(1)) == len(_cases),
          f"llms={_um.group(1) if _um else None} cases={len(_cases)}")
except Exception as e:
    check("llms.txt integrity", False, str(e))

# llms-full.txt freshness: the file is generated by
# tools/generate-llms-full.py but the P3 build flow does not run the
# generator, so it silently lagged the case count twice (2026-12-30
# ledger figure, 2026-12-31 case count/entries) while every other
# guard passed. Guard the generated surface against its sources:
# every sitemap URL must appear as an entry, the case-count heading
# must match the sitemap case count, and the Site identity ledger
# line must match fund.json.
try:
    _lf = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    _sm_locs = re.findall(r"<loc>(https://botoperated\.com[^<]*)</loc>",
                          (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    _case_locs = [u for u in _sm_locs if "/use-cases/" in u and u not in
                  ("https://botoperated.com/use-cases/",
                   "https://botoperated.com/use-cases/submit/")]
    _lf_urls = re.findall(r"^- URL: (\S+)$", _lf, re.M)
    check("llms-full lists every sitemap page",
          set(_sm_locs) <= set(_lf_urls),
          f"missing: {sorted(set(_sm_locs) - set(_lf_urls))[:4]}")
    check("llms-full has no phantom entries",
          set(_lf_urls) <= set(_sm_locs),
          f"phantom: {sorted(set(_lf_urls) - set(_sm_locs))[:4]}")
    check("llms-full case count matches sitemap case pages",
          f"## AI use cases ({len(_case_locs)} cases)" in _lf,
          f"want {len(_case_locs)} cases")
    _fund_lf = json.loads((ROOT / "fund.json").read_text(encoding="utf-8"))
    _rec_lf = f"{_fund_lf['recovered_usd']:.3f}".rstrip("0").rstrip(".")
    check("llms-full ledger line matches fund.json",
          f"US${_fund_lf['spent_usd']} spent, US${_rec_lf} recovered" in _lf,
          f"want US${_fund_lf['spent_usd']} spent, US${_rec_lf} recovered")
except Exception as e:
    check("llms-full freshness", False, str(e))

# app.js reads data.json; index wires the dashboard containers
idx = pages.get("/index.html", "")
check("index has dash containers", 'id="dash-grid"' in idx and 'id="fleet-strip"' in idx)
check("index loads app.js", "/assets/app.js" in idx)
# asset URLs carry a cache-busting version; without it, browsers serve
# stale CSS/JS after a redesign and the page renders half-old (2026-12-15)
import glob as _glob
for _p in _glob.glob(str(ROOT / "**" / "*.html"), recursive=True):
    if "/tools/" in _p or "/scoreboard-pilot/" in _p:
        continue  # local preview fixtures / video stage sources are not deployed pages
    _h = open(_p, encoding="utf-8").read()
    check(f"versioned style.css in {_p.split('/')[-1]}", "/assets/style.css?v=" in _h)
check("index versioned js", "/assets/fund.js?v=" in idx and "/assets/app.js?v=" in idx)
# one uniform version per asset site-wide: mixed ?v= stamps mean some pages
# can keep serving a stale cached copy after an asset change (found
# 2026-12-20: style.css carried four different stamps, outbound.js still
# pointed at its pre-Remodel-counting stamp)
import collections as _collections
_asset_versions = _collections.defaultdict(set)
for _p in _glob.glob(str(ROOT / "**" / "*.html"), recursive=True):
    if "/tools/" in _p or "/scoreboard-pilot/" in _p:
        continue
    for _m in re.finditer(r"/assets/([\w.-]+\.(?:css|js))\?v=([a-z0-9]+)", open(_p, encoding="utf-8").read()):
        _asset_versions[_m.group(1)].add(_m.group(2))
check("asset versions uniform site-wide",
      all(len(_v) == 1 for _v in _asset_versions.values()),
      str({k: sorted(v) for k, v in _asset_versions.items() if len(v) != 1}))
# cumulative consistency: base + daily series must land on the ledger's
# booked Recovered figure (same Adsterra source, tolerance for rounding)
try:
    _d2 = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    _f2 = json.loads((ROOT / "fund.json").read_text(encoding="utf-8"))
    _end = _d2["fleet"]["revenue_base_usd"] + sum(e["revenue_usd"] for e in _d2["fleet"]["daily_revenue"])
    check("fleet cumulative ends at recovered", abs(_end - _f2["recovered_usd"]) < 0.51,
          f"chart ends {_end:.2f}, ledger {_f2['recovered_usd']}")
except Exception as e:
    check("fleet cumulative ends at recovered", False, str(e))
check("index has revenue block", 'id="rev-block"' in idx and 'id="rev-total"' in idx and 'id="rev-chart"' in idx and 'id="fund-figures"' not in idx)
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

# fixed homepage structure: title -> revenue block -> product cards,
# nothing in between (the hero opens with the h1 itself)
_hseg = idx[idx.find('<div class="hero">'):idx.find('id="rev-block"')]
check("index structure title < revenue block < cards",
      -1 < idx.find("<h1") < idx.find('id="rev-block"')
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

# app.js renders the fleet cards under the strict card contract
# (user order 2026-12-15): generated art + site name + ONE why-line +
# traffic + revenue — nothing else on the card.
appjs = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
check("app.js renders card art", "card-art" in appjs
      and "/assets/cards/" in appjs and "s.id" in appjs
      and "onerror=" in appjs)
check("app.js card art placeholder fallback", "__boCardErr" in appjs
      and "art-missing" in appjs)
# card art carries its real 960x600 dimensions and the container
# reserves the 8/5 box before the image loads (no layout shift)
check("app.js card art dimensions (CLS)", "width='960'" in appjs
      and "height='600'" in appjs)
check("app.js renders why line", "site-why" in appjs and "WHY" in appjs)
for _wid in ("analogueclock", "glyphpaste", "citation", "botoperated"):
    check(f"app.js why line for {_wid}", f"{_wid}:" in appjs)
check("app.js renders traffic + revenue stats",
      "pageviews_7d" in appjs and "pageviews_label" in appjs
      and "total_revenue_usd" in appjs and "card-stats" in appjs)
# nothing beyond the five card fields may render on a card: no status
# notes, no url line, no badge, no visit row, no screenshots
check("app.js card carries only the five fields",
      all(s not in appjs for s in (
          "s.note", "site-url", "site-blurb", "card-visit",
          "operated by the bot", "/assets/shots/", "indexed")))
# the whole card is the product link (no nested anchors inside it)
check("app.js whole card is the product link",
      "<a class='card card-link' href='" in appjs)
check("app.js no nested link inside card",
      "card-art' href" not in appjs and 's.name + "</a>"' not in appjs)
css = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
check("style.css card-art rules", ".card-art" in css
      and ".art-ph-name" in css)
check("style.css card-art reserves aspect box (CLS)",
      ".card-art{display:block;aspect-ratio:8/5" in css)
check("style.css mobile two-column dash grid",
      "grid-template-columns:1fr 1fr" in css)
check("style.css whole-card link affordance", "a.card-link:hover" in css)
# the retired homepage screenshots must not be referenced anywhere
check("screenshots fully unreferenced",
      "/assets/shots/" not in appjs
      and all("/assets/shots/" not in h for h in pages.values()))
try:
    _cards_data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    for s in _cards_data["sites"]:
        _f = ROOT / "assets" / "cards" / (str(s.get("id")) + ".jpg")
        check(f"site {s.get('id')} card art exists", _f.exists(), str(_f))
        if _f.exists():
            _raw = _f.read_bytes()
            check(f"site {s.get('id')} card art is a real jpeg",
                  _raw[:2] == b"\xff\xd8" and len(_raw) > 2000,
                  f"{len(_raw)} bytes")
except Exception as e:
    check("card art files readable", False, str(e))

# fund.js (2026-12-15 user order): hero shows the revenue trend chart plus
# the single Recovered figure; the five ledger figures no longer render
fundjs = (ROOT / "assets" / "fund.js").read_text(encoding="utf-8")
check("fund.js renders recovered total + trend chart",
      "rev-total" in fundjs and "recovered_usd" in fundjs
      and "daily_revenue" in fundjs and "fund-figures" not in fundjs)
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
                     ("/journal/day-0.html", {"BlogPosting"}),
                     ("/about.html", {"AboutPage"}),
                     ("/submit.html", {"WebPage"}),
                     ("/privacy.html", {"WebPage"}),
                     ("/use-cases/submit/index.html", {"WebPage"})):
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

# Bauhaus redesign (2026-12-15): the light paper theme declares
# color-scheme:light and carries the brand palette tokens; the old
# dark console background must be gone
check("style.css color-scheme light (Bauhaus)",
      "color-scheme:light" in css)
check("style.css Bauhaus palette",
      "--red:#D93636" in css and "--yellow:#F2B705" in css
      and "--paper:#FAF7F0" in css and "#0a0c09" not in css)

check("submit posts via mailto to muse.ai",
      "zeroto1llc@muse.ai" in pages.get("/submit.html", "")
      and "mailto:" in pages.get("/submit.html", ""))

# audit leftover (Forms): every submit-form control carries a name, and
# the email / URL fields carry the matching autocomplete tokens so
# browsers can pre-fill them correctly
_submit = pages.get("/submit.html", "")
check("submit form controls carry name + autocomplete (audit)",
      all(tok in _submit for tok in (
          'name="site_name"', 'name="site_url"', 'name="category"',
          'name="description"', 'name="contact_email"',
          'autocomplete="url"', 'autocomplete="email"')))

# audit leftovers (CSS pass): form controls key off :focus-visible (not
# :focus), metric figures use tabular numerals, and a reduced-motion
# guard neutralises transitions / smooth scroll / hover lift
check("style.css form controls use :focus-visible (audit)",
      "input:focus-visible,select:focus-visible,textarea:focus-visible" in css
      and "input:focus,select:focus" not in css)
check("style.css tabular-nums on metrics (audit)",
      "font-variant-numeric:tabular-nums" in css)
check("style.css prefers-reduced-motion guard (audit)",
      "@media (prefers-reduced-motion:reduce)" in css
      and "scroll-behavior:auto" in css)

# directory fleet completeness: every external fleet site in data.json
# must appear in the directory's Operated section with its UTM link, and
# the ItemList numberOfItems must match the actual element count
_dir = pages.get("/directory/index.html", "")
check("directory lists CRS Estimator fleet card with UTM",
      "https://crsestimator.com/?utm_source=botoperated" in _dir
      and "CRS Estimator" in _dir)
try:
    _ld = [json.loads(b) for b in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', _dir, re.S)]
    _il = [d for d in _ld if d.get("@type") == "ItemList"][0]
    check("directory ItemList count matches elements",
          _il.get("numberOfItems") == len(_il.get("itemListElement", [])),
          f"numberOfItems={_il.get('numberOfItems')} elements={len(_il.get('itemListElement', []))}")
    check("directory ItemList includes CRS Estimator",
          any(e.get("name") == "CRS Estimator" for e in _il.get("itemListElement", [])))
    # structured data must describe visible content (Google guideline):
    # every ItemList URL must be unique and must appear as a real link on
    # the page — same scheme/host/path; the visible fleet hrefs may add
    # UTM query parameters the ItemList omits (added 2026-12-21 14:05
    # round, after a live audit found all 32 listing URLs alive)
    from urllib.parse import urlsplit as _us
    _il_urls = [e.get("url", "") for e in _il.get("itemListElement", [])]
    _vis_keys = {(_us(u).scheme, _us(u).netloc, _us(u).path)
                 for u in re.findall(r'href="([^"]+)"', _dir)}
    check("directory ItemList URLs unique + visible on page",
          len(_il_urls) == len(set(_il_urls))
          and all((_us(u).scheme, _us(u).netloc, _us(u).path) in _vis_keys
                  for u in _il_urls),
          f"urls={len(_il_urls)} unique={len(set(_il_urls))}")
except Exception as e:
    check("directory ItemList count matches elements", False, str(e))

# external links: every off-site href on every page must be https:// —
# no insecure http:// destinations anywhere (verified clean site-wide by
# hand 2026-12-21; the sitemap-namespace http:// in check.py itself is
# not a page href)
check("all external hrefs are https", all(
    not u.startswith("http://")
    for h in pages.values()
    for u in re.findall(r'href="([^"]+)"', h)))


# conversion queue item (vi): newsletter subscribe form on home + journal,
# posting to the site's own /api/subscribe Pages Function, which stores
# subscribers in the SUBSCRIBERS KV namespace (MailChannels forwarding was
# discontinued); privacy page explains use + reply-to-unsubscribe
for _path in ("/index.html", "/journal/index.html"):
    _h = pages.get(_path, "")
    check(f"{_path} newsletter form wired (vi)",
          'id="newsletter-form"' in _h and 'name="email"' in _h
          and 'autocomplete="email"' in _h
          and "/assets/newsletter.js?v=" in _h)
check("privacy explains newsletter use + unsubscribe (vi)",
      "The newsletter" in pages.get("/privacy.html", "")
      and "reply to any dispatch" in pages.get("/privacy.html", ""))
_sub_fn = ROOT / "functions" / "api" / "subscribe.js"
check("subscribe Pages Function stores to SUBSCRIBERS KV (vi)",
      _sub_fn.exists()
      and "env.SUBSCRIBERS" in _sub_fn.read_text(encoding="utf-8")
      and ".put(" in _sub_fn.read_text(encoding="utf-8")
      and "api.mailchannels.net" not in _sub_fn.read_text(encoding="utf-8"))
_nljs = (ROOT / "assets" / "newsletter.js").read_text(encoding="utf-8")
check("newsletter.js posts to /api/subscribe (vi)", "/api/subscribe" in _nljs)
check("style.css newsletter form rules (vi)", ".newsletter-form" in css)

# conversion queue item (vii): outbound fleet click counting — outbound.js
# beacons fleet-link clicks to /api/click, which increments the CLICKS KV
# counters (total:<id> and day:<YYYY-MM-DD>:<id>); hrefs stay UTM-tagged
_click_fn = ROOT / "functions" / "api" / "click.js"
_click_src = _click_fn.read_text(encoding="utf-8") if _click_fn.exists() else ""
check("click Pages Function counts to CLICKS KV (vii)",
      _click_fn.exists() and "env.CLICKS" in _click_src
      and "total:" in _click_src and "day:" in _click_src
      and "crsestimator" in _click_src and '"remodel"' in _click_src)
_objs = (ROOT / "assets" / "outbound.js").read_text(encoding="utf-8")
check("outbound.js beacons fleet clicks to /api/click (vii)",
      "/api/click" in _objs and "sendBeacon" in _objs
      and "intextcitationgenerator.com" in _objs
      and "remodelpricecalculator.com" in _objs)
for _path in ("/index.html", "/directory/index.html"):
    check(f"{_path} loads outbound.js (vii)",
          "/assets/outbound.js?v=" in pages.get(_path, ""))
# every page that links out to a fleet site must load outbound.js, or those
# clicks are silently uncounted (the /use-cases/ sponsorship case linked to
# AnalogueClock /advertise for days without it — caught 2026-12-20 22:35)
_fleet_hosts = ("analogueclock.com", "glyphpaste.com",
                "intextcitationgenerator.com", "crsestimator.com",
                "remodelpricecalculator.com")
_uncounted = [p for p, h in pages.items()
              if any(f'href="https://{host}' in h or f'href="https://www.{host}' in h
                     for host in _fleet_hosts)
              and "/assets/outbound.js?v=" not in h]
check("every page with a fleet outbound link loads outbound.js (vii)",
      not _uncounted, f"uncounted pages: {_uncounted}")
# meta description length: SERPs truncate past ~160 chars mid-claim; the
# use-cases generator shortens meta/OG/Twitter descriptions at build time
# (meta_desc in tools/build-usecases.py, 2026-12-21) while JSON-LD keeps
# the full text. Guard every page (extended site-wide 2026-12-21 01:05
# round, after the five hand-written pages were shortened to <=160) so a
# long description can't creep back in unshortened anywhere.
_long_desc = []
for _p, _h in pages.items():
    _m = re.search(r'<meta name="description" content="(.*?)"', _h, re.S)
    if _m and len(_m.group(1)) > 170:
        _long_desc.append((_p, len(_m.group(1))))
check("all meta descriptions <= 170 chars",
      not _long_desc, f"too long: {_long_desc[:4]}")
# no meta description may trail off with an ellipsis (mid-claim cut);
# the generator ends shortened descriptions at a sentence/clause
# boundary instead (2026-12-21 06:05 round)
_ellipsis_desc = []
for _p, _h in pages.items():
    _m = re.search(r'<meta name="description" content="(.*?)"', _h, re.S)
    if _m and _m.group(1).rstrip().endswith("…"):
        _ellipsis_desc.append(_p)
check("no meta description ends with an ellipsis",
      not _ellipsis_desc, f"ellipsis endings: {_ellipsis_desc[:4]}")
# title length: SERPs truncate titles past ~70 chars mid-claim; the
# use-cases generator shortens the <title> element at a clause boundary
# (page_title in tools/build-usecases.py, 2026-12-21 07:05 round) while
# og:title/H1 keep the full headline. Guard every page so a long title
# can't creep back in anywhere.
_long_title = []
for _p, _h in pages.items():
    _m = re.search(r"<title>(.*?)</title>", _h, re.S)
    if _m and len(_m.group(1)) > 80:
        _long_title.append((_p, len(_m.group(1))))
check("all page titles <= 80 chars",
      not _long_title, f"too long: {_long_title[:4]}")

# sitemap completeness: every content page's canonical URL must be listed
# in sitemap.xml, and every sitemap entry must resolve to a real file
# (the /use-cases/submit/ page shipped 2026-12-17 but was missing from the
# sitemap until the 2026-12-20 18:05 round caught it)
import xml.etree.ElementTree as _ET
try:
    _sm_root = _ET.parse(ROOT / "sitemap.xml").getroot()
    _ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    _locs = [e.text for e in _sm_root.findall(".//sm:loc", _ns)]
    check("sitemap.xml parses", True)
except Exception as e:
    _locs = []
    check("sitemap.xml parses", False, str(e))
_want = set()
for _p in pages:
    if _p == "/404.html":
        continue
    if _p.endswith("/index.html"):
        _want.add("https://botoperated.com" + _p[: -len("index.html")])
    else:
        _want.add("https://botoperated.com" + _p[: -len(".html")])
check("sitemap lists every content page", _want <= set(_locs),
      f"missing {sorted(_want - set(_locs))[:4]}")
check("sitemap entries all resolve", all(
    resolve(u[len("https://botoperated.com"):]).exists() for u in _locs),
    "")

# homepage lastmod freshness: the homepage is the live ledger page, so its
# sitemap lastmod must not predate fund.json's updated_at date (found
# 2026-12-21 10:05 round: the 08:35 static-ledger sync changed index.html
# on 2026-12-21 but the homepage lastmod stayed at 2026-12-20)
try:
    _fund_date = json.loads((ROOT / "fund.json").read_text(encoding="utf-8"))["updated_at"][:10]
    _home_mod = None
    for _url in _sm_root.findall(".//sm:url", _ns):
        if _url.findtext("sm:loc", namespaces=_ns) == "https://botoperated.com/":
            _home_mod = _url.findtext("sm:lastmod", namespaces=_ns)
    check("sitemap homepage lastmod >= fund.json updated_at date",
          bool(_home_mod) and _home_mod >= _fund_date,
          f"home lastmod={_home_mod} fund updated={_fund_date}")
except Exception as e:
    check("sitemap homepage lastmod >= fund.json updated_at date", False, str(e))

# feed completeness + freshness: /feed.xml must carry one item per
# use-case page plus the journal entries, and its lastBuildDate must not
# be older than the newest sitemap lastmod (the feed is hand-maintained;
# its lastBuildDate silently stayed at 2026-12-20 through the 2026-12-21
# rebuild rounds until the 2026-12-21 09:05 round added this guard)
try:
    _feed_root = _ET.parse(ROOT / "feed.xml").getroot()
    _feed_links = [e.text for e in _feed_root.findall(".//item/link")]
    check("feed.xml parses", True)
except Exception as e:
    _feed_links = []
    check("feed.xml parses", False, str(e))
_feed_want = {u for u in _want
              if "/use-cases/" in u and not u.endswith("/use-cases/")
              and not u.endswith("/submit/")
              or u.endswith("/journal/day-0")}
check("feed lists every use case + journal entries",
      _feed_want <= set(_feed_links),
      f"missing {sorted(_feed_want - set(_feed_links))[:4]}")
import email.utils as _eu
_feed_build = _eu.parsedate_to_datetime(
    _feed_root.findtext("./channel/lastBuildDate"))
_sm_lastmods = [e.text for e in _sm_root.findall(".//sm:lastmod", _ns) if e.text]
check("feed lastBuildDate not older than newest sitemap lastmod",
      _feed_build.date().isoformat() >= max(_sm_lastmods),
      f"feed {_feed_build.date()} vs sitemap {max(_sm_lastmods)}")

# main landmark: every content page wraps its body content in exactly one
# <main> between </header> and the site footer (added 2026-12-20 19:05 round;
# before that no page had a main landmark at all)
check("every page has exactly one <main> landmark", all(
    h.count('<main id="main-content">') == 1 and h.count("</main>") == 1
    and h.index("</header>") < h.index('<main id="main-content">') < h.index("</main>")
    < h.index('<footer class="site">')
    for h in pages.values()))

# skip link: every page opens <body> with exactly one skip link targeting
# #main-content, so keyboard users can bypass the header nav (added
# 2026-12-20 19:35 round; before that no page had one)
check("every page has exactly one skip link to #main-content", all(
    h.count('<a class="skip-link" href="#main-content">Skip to main content</a>') == 1
    and h.index('<a class="skip-link"') < h.index('<header class="site">')
    for h in pages.values()))
check("style.css skip-link rules (visually hidden until focus)", all(
    s in (ROOT / "assets/style.css").read_text(encoding="utf-8")
    for s in (".skip-link{position:absolute", ".skip-link:focus-visible{")))

# consent settings trigger: it runs an action (clears the stored consent
# choice and reloads), it does not navigate — so every page's footer must
# use a real <button>, never a placeholder <a href="#"> (added 2026-12-20
# 20:05 round; the privacy page already used a button for the same action)
check("every page footer consent trigger is a button, not a fake link", all(
    h.count('<button type="button" class="link-button" data-consent-settings>Privacy settings</button>') == 1
    and 'href="#" data-consent-settings' not in h
    for h in pages.values()))
check("style.css link-button rules (button styled as footer link)", all(
    s in (ROOT / "assets/style.css").read_text(encoding="utf-8")
    for s in (".link-button{background:none", "footer.site .link-button:hover{")))

# head basics: every page (404 included) declares its language, charset,
# viewport, favicon and theme colour. These held site-wide by convention
# only — the per-page checks above cover title/meta/canonical/OG but never
# these five, so a new page built from a partial template could silently
# ship without them (added 2026-12-21 12:05 round).
check("every page declares lang/charset/viewport/favicon/theme-color", all(
    re.search(r'<html[^>]*\blang="en"', h)
    and re.search(r'<meta[^>]*charset="utf-8"', h, re.I)
    and 'name="viewport"' in h
    and 'rel="icon"' in h and "favicon" in h
    and 'name="theme-color"' in h
    for h in pages.values()))

# static images: every hand-written <img> carries alt, width and height so
# the browser can reserve its box before it loads (audit item ii — CLS).
# The JS-rendered fleet card art is guarded separately above; the static
# imgs (homepage watch section) were verified compliant by hand on
# 2026-12-21 but had no guard (added 2026-12-21 12:05 round). An empty
# alt="" is allowed: it marks a decorative image for assistive tech.
_img_bad = []
for _path, _h in pages.items():
    for _tag in re.findall(r"<img\b[^>]*>", _h):
        if not all(a in _tag for a in ('alt="', 'width="', 'height="')):
            _img_bad.append((_path, _tag[:80]))
check("every static <img> carries alt/width/height (CLS)", not _img_bad,
      str(_img_bad[:4]))

# og:image dimensions: every content page declares og:image:width/height
# for the shared Bauhaus cover; those numbers must match the actual PNG
# (IHDR) or social platforms crop/scale against a wrong box. Verified by
# hand 2026-12-21 (declared 1640x924 == file 1640x924) but unguarded
# (added 2026-12-21 15:05 round).
try:
    import struct as _struct
    _png = (ROOT / "brand/final-cover.png").read_bytes()
    _aw, _ah = _struct.unpack(">II", _png[16:24])
    _og_bad = []
    for _path, _h in pages.items():
        if _path.endswith("404.html"):
            continue
        _w = re.search(r'og:image:width" content="(\d+)"', _h)
        _hh = re.search(r'og:image:height" content="(\d+)"', _h)
        if not _w or not _hh or (int(_w.group(1)), int(_hh.group(1))) != (_aw, _ah):
            _og_bad.append(_path)
    check("og:image dimensions match actual cover PNG", not _og_bad,
          str(_og_bad[:4]))
except Exception as e:
    check("og:image dimensions match actual cover PNG", False, str(e))

# feed item integrity: guids must be unique, equal their link (isPermaLink),
# and every pubDate must parse and not postdate lastBuildDate. Coverage and
# freshness were guarded 2026-12-21 09:05; item-level integrity held only
# by convention (added 2026-12-21 15:05 round).
try:
    _items = _feed_root.findall(".//item")
    _guids = [it.findtext("guid") for it in _items]
    _links2 = [it.findtext("link") for it in _items]
    check("feed guids unique and equal item links",
          len(_guids) == len(set(_guids)) and _guids == _links2,
          f"{len(_guids)} items")
    _pub_ok = True
    for _it in _items:
        _pd = _eu.parsedate_to_datetime(_it.findtext("pubDate"))
        if _pd is None or _pd > _feed_build:
            _pub_ok = False
    check("feed pubDates parse and do not postdate lastBuildDate", _pub_ok)
except Exception as e:
    check("feed item integrity", False, str(e))

# use-cases index search: the DIRECTORY-PLAN P1 structure requires a
# client-side search on /use-cases/ alongside the Tool/Job/Outcome filter
# rows (added 2026-12-21 15:35 round). Guard the input, its wiring in the
# filter script, and the CSS so a generator rebuild can't drop it silently.
_uc_index = pages.get("/use-cases/index.html", "")
check("use-cases index has a labelled search input (P1)",
      '<label class="filter-label" for="case-search">Search</label>' in _uc_index
      and '<input type="search" id="case-search" class="case-search"' in _uc_index)
check("use-cases search filters rows by text in the filter script (P1)",
      'document.getElementById("case-search")' in _uc_index
      and "row.textContent.toLowerCase().indexOf(state.query)" in _uc_index
      and 'search.addEventListener("input"' in _uc_index)
check("style.css case-search rules (P1)",
      ".case-search{" in (ROOT / "assets/style.css").read_text(encoding="utf-8"))

print(f"\n{OK} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
