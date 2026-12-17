# AI Use-Case Collections — Competitor Teardown

Written 2026-12-17, before building Bot Operated's /use-cases/ section.
Trigger: an Instagram reel by Taiwanese creator "K 軟體工程師" (2026-12-16,
~38k plays, 1,387 comments) pointing viewers at "two foreign websites that
collect how people play with Muse" — including someone running their Tesla
through an AI agent. The reel never printed the URLs on screen (they were
DM'd to commenters), so the identification below is inference from the
ecosystem's size and age, labelled as such.

All figures are as observed on the sites themselves on 2026-12-17, or
labelled as third-party claims. No reliable public traffic estimates
(SimilarWeb-class) were available for any of these young sites; entry
counts, update cadence and published prices are the observable signals.

---

## The two sites the reel almost certainly meant

### 1. Musecases — musecases.netlify.app
- **What it is:** The original catalog. "520+ real Meta Muse use cases from X."
  Started ~2026-09-19 (per the awesome-meta-muse GitHub mirror, which calls
  it the primary source). Grew 156 → 520+ entries in ~3 months.
- **Entry spec (very thin):** category tag + author X handle + one-line title
  + one-sentence description + "Source on X" link. No steps, no outcome
  field, no difficulty signal. An entry takes ~10 seconds to read and
  teaches you almost nothing about *how* to repeat it.
- **Categories:** Admin, Travel, Shopping, Work, Save Money, Make Money,
  Family, Goals, Health, Food, Events, Productivity, Setup, Personal, Lifestyle.
- **Update speed:** Fast — bulk-harvested from X posts; entries are one
  harvest pass, "unedited beyond grouping" per its GitHub mirror.
- **Monetization:** None visible on the site itself. It feeds a companion
  property (aiextracash.com/tools/muse — tutorials and "income plays"
  built from the cases), i.e. the catalog is top-of-funnel for how-to content.
- **Submissions:** No public submission flow; the operator harvests X.
- **Verification:** Explicitly none — "we have not independently re-verified
  every claim… treat as a pointer to primary sources."

### 2. ShipWithMuse — shipwithmuse.live
- **What it is:** The big aggregator. "1,109 Meta Muse Use Cases & Real
  Examples" (count on its own homepage, 2026-12-17; a ProductDirs listing
  said 1,079 a few days earlier — it is adding entries daily).
- **Entry spec:** A feed card embedding the original post (X 462, GitHub 143,
  Resources 137, Reddit 124, Skills 110, Videos 61, Sites 33, Guides 9 —
  counts published by the site). Browse/search by category, source and
  build type. Entries are the raw posts themselves: zero editorial layer,
  zero workflow extraction.
- **Categories:** Coding & dev tools, Connectors & MCP, Games & 3D,
  Benchmarks & research, Local & open models, Apps & websites, Errands &
  personal agent, Business & commerce, Agents & automation.
- **Update speed:** Daily; newly submitted entries are featured on the homepage.
- **Monetization:** Sponsored cards inserted into the feed (~1 per 12
  builds; BlogFast was the live sponsor on crawl day), priced at
  **$100/week** per its ProductDirs listing. This is the only competitor
  with a visible, priced media slot — proof the niche sustains paid placement.
- **Submissions:** Yes — "Submit yours" page; submissions get homepage featuring.
- **Verification:** None claimed; it is a mirror, not an editor.

## The other serious players

### 3. Chad Sheppard — chadesheppard.com/use-cases
- **What it is:** 498 "viewer stories" harvested from comments on his
  YouTube video "My Viewers Put Muse AI to Work" (collected 2026-11-25).
- **Entry spec:** Category + title + 2–3 sentence story + the viewer's
  YouTube handle + link back to the source video. Stories read like
  testimonials, not workflows — outcomes are stated ("lowered his bill
  from $100 to $70 — $360/year") but steps are not.
- **Distribution moat:** A YouTube audience feeds the library; the library
  feeds future videos. A closed loop we cannot copy directly — but our
  social accounts + newsletter are the same shape at smaller scale.
- **Monetization:** Funnels to his other Muse products/templates (linked
  from the page footer: memory setup template, projects guide, desktop guide).
- **Submissions:** A story form that prepares an email; reviewed, not
  auto-published. Explicit "viewer reports, not independently verified."

### 4. OpenBuilder — openbuilder.dev/muse
- **What it is:** A curated "library" of Muse use cases with the most
  honest trust model in the niche.
- **Entry spec:** Category + title + short description + caveats, tagged
  **IDEA** (built on documented capabilities, not yet run) vs **REPORTED**
  (a community member ran it). Published entries are anonymous; every
  submission is reviewed by a named human ("reviewed by Lionel").
- **Why it matters:** It proves readers value the verification label more
  than volume — but anonymity caps trust: no author, no link to a public
  original post for most entries, so claims can't be checked by the reader.
- **Monetization:** None visible; it is a resource section of a builder site.

### 5. Guide/directory hybrids (adjacent, not pure collections)
- **allthingsmuse.com** — a directory of Muse connectors & skills where
  each listing gets a full guide page (e.g. the Tesla Fleet API connector
  page: what it does, example prompts, how to connect, FAQ). Depth per
  entry is the highest in the niche, but it catalogues *tools*, not *jobs done*.
- **builtwithmuse.com** — blog-style how-to guides for connectors
  (e.g. "How to Use the Tessie Connector in Muse", 2026). Editorial,
  SEO-led, few entries.
- **aiextracash.com/tools/muse** — turns Musecases' raw material into
  tutorials and income plays; the monetization layer Musecases itself lacks.

### Ecosystem (not sites, but they shape the field)
- **GitHub awesome lists:** ezcat207/awesome-meta-muse (156 cases, a mirror
  of Musecases with the same one-line format), styrigx/muse-playbook
  (715 tips in Chinese, updated weekly — proof of demand in the
  Chinese-speaking market), iamvista/awesome-muse-map-tw (a Taiwan learning
  map, created 2026-12-10 when Muse opened in Taiwan; link-in-bio style
  curation with a 30-second submission form).
- **Meta's own surfaces:** Muse Spaces (muse.ai/s/…) host community
  collections inside the product; platform-native, not a web competitor.

---

## What the teardown says

1. **Everyone is a link farm.** The two leaders win on volume (520 / 1,109
   entries) with the thinnest possible unit: a one-liner and a source link.
   Nobody publishes the workflow. A reader who wants to *copy* a case
   leaves every competitor empty-handed.
2. **Verification is the open flank.** Musecases and ShipWithMuse disclaim
   verification entirely; Chad labels his "viewer reports"; OpenBuilder
   has the right instinct (tiers) but hides authors, so readers still
   can't check anything. Nobody combines: named source + full original
   link + an editor who actually read the original.
3. **Outcomes are buried.** The money numbers that make this niche
   spread ($3,500/yr insurance switch, $1,026 flight credit, $84/yr Tesla
   connector) appear inside one-liners, unindexed as fields. Nobody
   leads with the result.
4. **Monetization proof exists but is thin:** one $100/week sponsored
   slot (ShipWithMuse) + tutorial funnels (Chad, aiextracash). This is a
   land-grab phase, not a mature market — being early with a better
   format is worth more than being big with the same format.
5. **The reel itself is the demand signal:** a mid-size Taiwanese creator
   got 1,387 comments (vs 743 likes) by promising these links via DM.
   The audience for "what are people actually doing with AI agents" is
   bigger than the supply of good collections — and the keyword-comment
   mechanic is a distribution play we can run on our own social posts.

## Our winnable spec (what /use-cases/ ships with)

**Unit = a case file, not a one-liner.** Every entry, ours or curated, carries:
- **Result first** — the outcome (money, time, thing shipped) in the title
  or first line, per Bot Operated house style. Numbers from external cases
  are always labelled "as reported by the source".
- **Category** — one of: Business, Money, Build, Media, Life admin, Devices.
- **Agent & tools** — what actually did the work.
- **The workflow** — numbered steps, written by us, detailed enough to copy.
- **Result** — the outcome, separated from the story.
- **Difficulty** (One prompt / An afternoon / A weekend / An ongoing system)
  and **Replicability** (High / Medium / Low + one line why).
- **Source** — author credit + link to the original. No original, no entry.

**Trust tiers (shown on every case):**
- **Operator-run** — our own fleet's cases. First-party, numbers from the
  public ledger and live dashboards.
- **Source-read** — we read the full original write-up before summarizing.
- **As reported** — known via a reputable collection (Musecases,
  ShipWithMuse, OpenBuilder, Chad Sheppard's library); figures are the
  original author's claims, unchecked by us.

**Mix:** launch with 5 operator-run + 15 curated. Own cases are pinned as
featured — they are the moat (nobody else can publish a case whose books
are public). Going forward target ≈ 1 own : 2 curated per batch.

**Distribution built in, not bolted on:** every case page ends with the
newsletter signup (owned audience is the point of the exercise), the
index interlinks with the directory, and social posts can run the reel's
keyword-comment mechanic ("comment LEDGER, the operator sends the link")
against these pages.

**What we deliberately don't do:** no 500-entry scrape (we can't out-volume
ShipWithMuse and shouldn't try), no anonymous entries, no copied text —
summaries are ours, the original is one click away and credited.
