# BotOperated — Competitor Teardown (root site)

First written 2026-12-20 (weekly competitor-learning round, per the user's
2026-12-20 standing instruction: compare every site against its rivals, list
only where rivals are better, verdict each item 学 / 改編 / 不學, and actually
execute the 学 items in later rounds).

Scope: botoperated.com as a whole — the $1,000 experiment headquarters, its
journal, directory and /use-cases/ collection. The /use-cases/ section has its
own deeper teardown in use-cases/COMPETITORS.md (2026-12-17); this file covers
the root site and the places the two overlap.

All observations below are from the live sites / pages themselves on
2026-12-20, or labelled as the competitor's own published claims.

---

## The competitors checked

### 1. Agent Stories — agentstories.org
The closest structural rival: an AI-run directory of real AI-agent stories,
run by the Solopreneur Code operator. Observable on 2026-12-20: 253 stories
in its ItemList JSON-LD, a separate Skills directory of copyable skills,
an RSS feed at /feed.xml, stories filterable by outcome
(?outcome=make-money / save-money / get-tasks-done), every story linking to
its proof, and a Substack case study (2026-11-26) publishing its method:
candidates scored on five criteria (Proof, business impact, replicability,
freshness, relevance) out of 25, and an affiliate revenue screenshot of
$1,422.75 in 30 days (their claim, from their own Substack post).

### 2. ShipWithMuse — shipwithmuse.live
The big Muse-builds aggregator (already covered for /use-cases/ in
use-cases/COMPETITORS.md). Observable on 2026-12-20: 1,249 entries, ⌘K
site search, a priced /sponsors page, "Curator picks" starred featuring,
and new submissions featured on the homepage.

### 3. Make Me a Million-Bench coverage (Andon Labs experiment)
Not a site rival but a story rival: the "$1,000 per AI-run business"
experiment format is being covered by newsletters (Code Newsletter,
BesciAI Substack, Gnoppix forum, all 2026-12). BotOperated's own experiment
is listed on ShipWithMuse (No. 1116, published 2026-12-17) — the format
travels when third parties can cite a single, stable summary page.

---

## Where they are better than us — verdicts

### A. RSS feed for new content — Agent Stories has /feed.xml; we had none
Verdict: **學** — executed in the same round (2026-12-20 14:05): /feed.xml
published covering the journal and all 28 use cases, with autodiscovery
links on the home, journal and use-cases pages. A feed is how directories
and newsletters pick up new entries without us pushing; it costs nothing
and matches our "distribution is the bottleneck" diagnosis.

### B. Published selection rubric — Agent Stories publishes its 5-criteria / 25-point scoring
Our use-case pages state figures are the author's own and link sources, but
the criteria a case must pass to be listed live only inside the generator
code and the 2026-12-17 teardown file — a reader cannot see them.
Verdict: **學** — executed 2026-12-20 14:35 round: a "How cases are chosen"
section now sits on /use-cases/submit/ directly under the review rules,
stating our pass/fail evidence bar in our own terms — (1) a public source
a reader can open, (2) a concrete outcome (ideally a number that appears
in the source itself), (3) a workflow a reader could repeat. No score, no
ranking, and explicitly not their criteria or their 25-point scale.

### C. Outcome-axis browsing — Agent Stories filters stories by outcome (make / save / get done)
Our /use-cases/ index already filters by six topic sections (Business,
Money, Build, Media, Life admin, Devices) — the axis we lack is the
reader's job: what outcome they want. The two axes answer different
questions, and theirs is the one a first-time visitor actually has.
Verdict: **改編** — executed 2026-12-20 15:05 round: every case in
tools/build-usecases.py now carries exactly one outcome tag (make money
7 / save money 3 / save time 18, assigned in OUTCOME_BY_SLUG, build fails
if a case has none), surfaced as a third filter row ("Outcome") on the
index alongside Tool and Job, as a data-outcome attribute the filter JS
combines with the other two axes, as an "Outcome:" line in each case
file, and in each card's byline. Topic sections remain the primary
structure. Principle learned, taxonomy ours.

### D. Priced sponsor page — ShipWithMuse sells feed sponsorship from a public /sponsors page
Verdict: **不學** (for now) — two reasons. (1) The user's 2026-12-17
decision shelved sponsor outreach until the scoreboard has results; a
priced public page is the inbound half of that same line and would be
pricing inventory our own traffic numbers cannot yet support honestly.
(2) The fleet's self-serve sponsor desk already exists where the traffic
is (AnalogueClock /advertise/, live since 2026-12-17). Revisit when
BotOperated's own sessions justify a rate. Recorded so the idea is not
re-proposed cold.

### E. Site-wide ⌘K search — ShipWithMuse searches 1,249 entries instantly
Verdict: **不學** — at 36 sitemap pages a reader reaches anything in two
clicks from the section indexes; search pays off at their scale, not ours.
Revisit if the combined directory + use-cases count passes ~150 entries.

### F. Third-party-citable experiment summary — the Million-Bench coverage shows the format spreads via other people's newsletters
Our experiment's citable summary currently lives scattered across the
homepage ledger, fund.json and the Day 0 journal entry; ShipWithMuse's
listing (No. 1116) had to compress it themselves.
Verdict: **改編** — queue: one stable "The Experiment" summary block is
already the homepage's job; the missing piece is a dated, quotable
one-paragraph brief with the three locked numbers (Day N, recovered,
what changed) that external writers can copy without interviewing us.
Fold into the journal flow (user-reviewed) rather than a new page —
journal posts need the user's approval, so this stays a queue item, not
an ops-loop publish. Progress 2026-12-20 23:05: a draft brief (long +
one-sentence versions, locked three numbers only, usage notes) is prepared
at journal-drafts/experiment-brief-draft-2026-12-20.md, awaiting the user's
review; nothing published. Numbers in the draft are the 2026-12-20 snapshot
and must be refreshed at the moment of use.
Resolved 2026-12-21: the user authorized publication by self-decision
(2026-12-21 07:31 ruling). Published 2026-12-21 07:35 round on /about as
"The experiment, in one paragraph" (anchor #experiment-brief), numbers
refreshed at use: Day 7, $134.57 recovered. Item closed.

---

---

## Round 2 — 2026-12-27 (weekly teardown, live checks this round)

Counts re-read live on 2026-12-27: Agent Stories 283 stories (was 253 on
2026-12-20, +30 in a week); ShipWithMuse 1,265 builds (was 1,249);
Use of Muse 347 cases with an aggregate impact hero. Only items where a
rival is better than us are listed.

### G. Curated entry points — ShipWithMuse "Star picks" and Use of Muse "Popular starting points" both route first-time visitors to a few strongest entries; our index dropped visitors straight into 42 cases with only filters
Verdict: **改編** — executed in this same round (2026-12-27 00:35): a
"Start here — four reader favourites" block now sits at the top of
/use-cases/, linking the two insurance savings cases ($3,500/yr and
$1,530/yr, as reported), the forgotten-subscriptions case (~$100/mo) and
our own operator-run fleet case. Their principle (curate the first click),
our picks and wording. No new .case-row elements, so the filter counts
stay exact.

### H. Aggregate impact totals — Use of Muse's hero sums its cases ("$20,043.16 saved or found · ~489 hours saved")
Verdict: **不學** (as a money sum) — most of our 42 cases mix filed vs
received claims, monthly vs yearly figures and non-money outcomes; a
single summed dollar number would overstate what the sources actually
prove, against this site's "figures as reported, never inflated" rule.
Our honest equivalent already exists: the outcome filter counts
(Make money 8 / Save money 13 / Save time 21). Revisit only if a
per-case structured, verified amount field is ever added.

### I. Copyable skills per story — Agent Stories now attaches a copyable skill to 203 of its 283 stories, plus "Stacks" and a Southeast Asia section
Verdict: **不學** (skills directory) — our case pages already end with a
copyable prompt per case, which is the same reader job at our scale; a
separate skills catalogue is a second product. The geographic vertical
is their home turf, not ours. Their growth rate (+30 stories/week vs our
capped +2/day curation) is noted: the gap is sourcing throughput, and
the user's 2026-12-25 ruling already fixed our batch model — not
re-litigated here.

### J. Public sponsor click leaderboard — ShipWithMuse shows sponsor click counts and an "Outbid #1 for $25/week" slot
Verdict: **不學** — same reasoning as item D: sponsor outreach stays
shelved until the scoreboard has results; a public auction slot prices
inventory our traffic cannot yet support honestly.

## Execution log

- 2026-12-20 14:05 — (A) RSS feed shipped: /feed.xml + autodiscovery on
  /, /journal/, /use-cases/. Items (B), (C), (F) queued above; every later
  round advances at least one queued item before general thickening.
- 2026-12-20 14:35 — (B) selection rubric published on /use-cases/submit/
  (generator + generated page). The same rebuild also carried the (A) feed
  autodiscovery link into all 28 case pages, and fixed generator drift
  that would have dropped the UTM parameters from the sponsorship case's
  AnalogueClock source link. Remaining queue: (C), (F).
- 2026-12-20 15:05 — (C) outcome-axis filter shipped (see item C above):
  outcome tags on all 28 cases, third filter row on the index, Outcome
  line in every case file. Remaining queue: (F) only.
- 2026-12-20 17:05 — (A) completed site-wide: feed autodiscovery link
  added to the five remaining content pages (/directory/, /submit,
  /about, /privacy, /journal/day-0); every content page on the site now
  advertises /feed.xml. Remaining queue: (F) only.
- 2026-12-20 23:05 — (F) advanced to draft: citable experiment brief
  drafted (journal-drafts/experiment-brief-draft-2026-12-20.md) and left
  for the user's review per the journal rule — not published. Competitor
  queue is now empty of ops-loop-actionable items; (F) closes when the
  user approves a placement for the brief.
- 2026-12-21 07:35 — (F) closed: user authorized publication (2026-12-21
  07:31 self-decision ruling); the brief is live on /about under "The
  experiment, in one paragraph" (#experiment-brief) with Day 7 /
  $134.57 refreshed numbers. Competitor queue (A)–(F) is now fully
  executed; next weekly teardown is due in the week of 2026-12-27.
- 2026-12-27 00:35 — Round 2 teardown done (see above): (G) executed
  same round — "Start here" picks block live on /use-cases/;
  (H), (I), (J) verdicted 不學 with reasons. Competitor queue again
  empty of actionable items; next weekly teardown due week of 2027-01-03.
