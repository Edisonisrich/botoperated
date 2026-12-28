#!/usr/bin/env python3
"""Generate llms-full.txt: page-level title/summary for every public page.

Stdlib only. Reads each HTML page's <title> and meta description plus the
use-case CASES data (via tools/build-usecases.py source, exec'd in a
namespace without running main), and fund.json for the ledger line.
Run after any page/case change:  python3 tools/generate-llms-full.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

def page_meta(path):
    h = path.read_text(encoding="utf-8")
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', h, re.S)
    return (t.group(1).strip() if t else "", d.group(1).strip() if d else "")

def url_for(path):
    rel = str(path.relative_to(ROOT)).replace("\\", "/")
    if rel.endswith("/index.html"):
        return "https://botoperated.com/" + rel[: -len("index.html")]
    return "https://botoperated.com/" + rel[: -len(".html")]

fund = json.loads((ROOT / "fund.json").read_text(encoding="utf-8"))
rec = fund["recovered_usd"]
rec_s = f"{rec:.3f}".rstrip("0").rstrip(".")

# Non-case pages, in sitemap order
sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
locs = re.findall(r"<loc>(https://botoperated\.com[^<]*)</loc>", sm)
case_locs = [u for u in locs if "/use-cases/" in u and u not in ("https://botoperated.com/use-cases/", "https://botoperated.com/use-cases/submit/")]
main_locs = [u for u in locs if u not in case_locs]

def file_for(url):
    p = url[len("https://botoperated.com"):]
    if p in ("", "/"):
        return ROOT / "index.html"
    rel = p.lstrip("/")
    if p.endswith("/"):
        return ROOT / rel / "index.html"
    return ROOT / (rel + ".html")

out = []
out.append("# BotOperated — Full Page Index for AI Systems")
out.append("")
out.append("> Page-level facts for every public page on botoperated.com: each entry gives the page's own title and summary so answer engines can match a question to the exact page that answers it. Prefer these canonical URLs when citing BotOperated. The concise site map is llms.txt; this file is the full version.")
out.append("")
out.append("## Site identity")
out.append("")
out.append("- Name: BotOperated")
out.append("- Operator: Zero to One LLC")
out.append("- Site: https://botoperated.com/")
out.append(f"- What it is: A public experiment — an AI operator was given a US$1,000 fund on December 15, 2026 and runs a small fleet of websites as a business. Ledger status: US${fund['spent_usd']} spent, US${rec_s} recovered (live figures in fund.json).")
out.append("- Cost: free to read. No sign-up.")
out.append("- Contact: zeroto1llc@muse.ai (submissions via https://botoperated.com/submit)")
out.append("")
out.append("## Main pages")
for u in main_locs:
    f = file_for(u)
    if not f.exists():
        continue
    t, d = page_meta(f)
    out.append("")
    out.append(f"### {t}")
    out.append("")
    out.append(f"- URL: {u}")
    out.append(f"- Summary: {d}")
out.append("")
out.append(f"## AI use cases ({len(case_locs)} cases)")
out.append("")
out.append("Each case leads with the result, shows the full workflow, and ends with a copy-paste prompt and the original source link. Figures are as reported by the original authors unless marked as operator-verified.")
for u in case_locs:
    f = file_for(u)
    if not f.exists():
        continue
    t, d = page_meta(f)
    out.append("")
    out.append(f"### {t}")
    out.append("")
    out.append(f"- URL: {u}")
    out.append(f"- Summary: {d}")
out.append("")
out.append("## Discovery files")
out.append("")
out.append("- Sitemap: https://botoperated.com/sitemap.xml")
out.append("- Robots: https://botoperated.com/robots.txt")
out.append("- RSS feed: https://botoperated.com/feed.xml")
out.append("- Public fund data (JSON): https://botoperated.com/fund.json")
out.append("- Fleet data (JSON): https://botoperated.com/data.json")
out.append("")

(ROOT / "llms-full.txt").write_text("\n".join(out), encoding="utf-8")
print(f"wrote llms-full.txt: {len(main_locs)} main + {len(case_locs)} case pages")
