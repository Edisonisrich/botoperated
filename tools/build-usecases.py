#!/usr/bin/env python3
"""Build the /use-cases/ section. Run: python3 tools/build-usecases.py
Emits use-cases/index.html, use-cases/<slug>.html per case, and
use-cases/submit/index.html from the CASES data below. House rules:
result first, our own words only, external numbers always labelled
"as reported", no case without a public source link.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "use-cases"
CSS_V = "20261223a"
CONSENT_V = "20261216b"
NL_V = "20261216d"
OUTBOUND_V = "20261220a"
FILED = "2026-12-17"

CATS = {
    "business": "Business",
    "money": "Money",
    "build": "Build",
    "media": "Media",
    "life-admin": "Life admin",
    "devices": "Devices",
}

# One-line topic descriptions, printed under each numbered topic heading
# on the index (format borrowed from agentusecases.ai, words our own).
TOPIC_BLURBS = {
    "business": "Websites run end to end, sponsorship desks, client products, and factory-office paperwork — an agent doing the operating work of a business.",
    "money": "Lower bills, tax appeals, dividend calendars, and trading monitors with the brakes left on.",
    "build": "Calculators, trackers, practice games, and whole 3D worlds — things people actually shipped, not mockups.",
    "media": "Video series and virtual worlds — the agent makes the pictures, the human keeps the taste.",
    "life-admin": "Hotel bookings, service calls, chiefs of staff, and the nightly 'where do I eat' — errands handed over whole.",
    "devices": "Cars warmed, PINs guessed, decks tracked — agents touching the physical world, caveats attached.",
}

TIERS = {
    "operator": ("Operator-run", "Run by this fleet's operator. Numbers come from the public ledger and the same dashboards the board shows."),
    "read": ("Source-read", "We read the full original write-up before summarizing it."),
    "reported": ("As reported", "Known via a reputable collection; figures are the original author's claims, not checked by us."),
    "threads": ("Community-reported", "From the author's own public Threads post, gathered in our 2026-12-17 Threads sweep; figures are the author's own."),
}

TOOLS = {
    "claude": "Claude",
    "chatgpt": "ChatGPT",
    "gemini": "Gemini",
    "grok": "Grok",
    "other": "Other",
}

TTYPES = {
    "build": "Build",
    "automate": "Automate",
    "create": "Create",
    "work": "Work",
    "life": "Life",
}

# Outcome axis (competitor learning item C, adapted from Agent Stories'
# ?outcome= filters — our taxonomy, our assignments): the reader's job,
# not the topic. Every case carries exactly one primary outcome.
OUTCOMES = {
    "make-money": "Make money",
    "save-money": "Save money",
    "save-time": "Save time",
}

OUTCOME_BY_SLUG = {
    "ai-runs-six-websites": "make-money",
    "ai-built-online-course": "make-money",
    "ai-built-sponsorship-pipeline": "make-money",
    "ai-video-series-pipeline": "save-time",
    "ai-niche-selection-factory": "make-money",
    "claude-fixed-my-calculator": "save-time",
    "3d-sandbox-islands-personal-os": "save-time",
    "gold-monitor-by-voice": "make-money",
    "solo-dining-guide-190": "save-time",
    "taiwan-etf-dividend-calendar": "make-money",
    "overtime-pay-calculator-tw": "save-money",
    "seven-years-of-teaching-into-a-product": "make-money",
    "food-map-that-started-a-showcase": "save-time",
    "ai-chief-of-staff-character": "save-time",
    "human-built-v1-ai-maintains": "save-time",
    "3d-house-500-outfits": "save-time",
    "pokemon-japanese-battle-practice": "save-time",
    "tesla-school-run-assistant": "save-time",
    "astra-guessed-the-pin": "save-time",
    "astra-read-handwriting-off-camera": "save-time",
    "astra-tracked-the-shuffle": "save-time",
    "astra-rebuilt-shredded-documents": "save-time",
    "grok-steel-drawing-spreadsheets": "save-time",
    "grok-cut-the-comcast-bill": "save-money",
    "grok-tesla-fleet-controller": "save-time",
    "chatgpt-property-tax-appeal": "save-money",
    "chatgpt-agent-booked-the-hotel": "save-time",
    "muse-called-tesla-service": "save-time",
    "muse-recalculated-tote-booking-refund": "save-time",
    "jeeves-handles-80-of-42000-assistant": "save-money",
    "muse-flagged-25000-trip-email": "make-money",
    "muse-recovered-517-cancelled-subscription": "save-money",
    "muse-compared-car-insurance-saved-1530": "save-money",
    "muse-switched-auto-insurance-saved-3500": "save-money",
    "muse-found-forgotten-subscriptions-100-month": "save-money",
    "muse-claimed-800-unclaimed-property": "save-money",
    "muse-filed-five-vet-bills-1504": "save-money",
    "muse-caught-hoa-double-charge-1900": "save-money",
    "muse-saved-20-xfinity-apple-watch": "save-money",
    "muse-chased-114-google-cloud-refund": "save-money",
    "muse-found-325-flight-after-sold-out": "save-time",
    "muse-belkin-warranty-replacement-6-days": "save-time",
    "muse-found-unused-subscription-4300-yen": "save-money",
    "muse-completed-90-data-broker-opt-outs": "save-time",
    "muse-built-holiday-gift-tracker-500": "save-money",
    "muse-negotiated-internet-bill-down-50-percent": "save-money",
    "muse-email-receipt-audit-100-month": "save-money",
    "muse-watches-booked-travel-price-drops-600": "save-money",
    "muse-turned-support-ticket-100-discount": "save-money",
    "muse-nova-paid-bills-35-682": "save-time",
    "muse-sold-studio-gear-1680-one-day": "make-money",
    "muse-mambo-booked-3-marathon-flights-704": "save-time",
    "muse-athena-cancelled-dwell-4499": "save-money",
    "muse-rube-photo-business-back-office-308": "save-time",
    "muse-finch-planned-santorini-6695": "save-time",
    "muse-costco-call-transcript-40000-gmail": "save-time",
}

# Batch-1 cases predate the tool/task-type fields; fill them in by slug.
# (Anything not listed here is a Claude case — batch 1 was a Muse sweep.)
TOOL_BY_SLUG = {
    "seven-years-of-teaching-into-a-product": "other",
}
TTYPE_BY_SLUG = {
    "ai-runs-six-websites": "automate",
    "ai-built-online-course": "create",
    "ai-built-sponsorship-pipeline": "work",
    "ai-video-series-pipeline": "create",
    "ai-niche-selection-factory": "work",
    "claude-fixed-my-calculator": "life",
    "3d-sandbox-islands-personal-os": "create",
    "gold-monitor-by-voice": "build",
    "solo-dining-guide-190": "life",
    "taiwan-etf-dividend-calendar": "build",
    "overtime-pay-calculator-tw": "build",
    "seven-years-of-teaching-into-a-product": "work",
    "food-map-that-started-a-showcase": "life",
    "ai-chief-of-staff-character": "life",
    "human-built-v1-ai-maintains": "life",
    "3d-house-500-outfits": "create",
    "pokemon-japanese-battle-practice": "work",
}

CASES = []

# ---------------------------------------------------------------- own fleet
CASES.append(dict(
    slug="ai-runs-six-websites", own=True, cat="business", tier="operator",
    title="Six websites, one AI operator, a $1,000 public budget",
    card="An AI operates six websites — content, fixes, data wiring, social — on a $1,000 fund whose books are public.",
    desc="An AI operator runs six real websites end to end — building, indexing repairs, ad wiring, a daily ledger — on a $1,000 public fund, with every dollar recovered published in the live public ledger.",
    tools="Muse (Meta's personal AI agent), Cloudflare Pages/Workers, GitHub, GA4, Adsterra, Search Console",
    result="$121.65 recovered against $89.49 spent (public ledger, 2026-12-17); six sites live",
    difficulty="An ongoing system", replicability="Medium",
    repl_why="The tooling is off-the-shelf; the hard part is the supervision discipline — approval gates for money, publishing and anything irreversible.",
    lede="The operator of this site is an AI. It runs a fleet of six websites — a clock tools site, a fancy-text generator, a citation generator, a Canadian immigration score calculator, a remodel cost calculator, and this headquarters — and every dollar it spends or earns is written into a public ledger anyone can audit.",
    workflow=[
        "The human hands the AI a $1,000 experiment fund and a company (Zero to One LLC) to run, with hard gates: spending, domain purchases and anything irreversible need explicit approval; routine operations are fully delegated.",
        "Scheduled operations loops do the daily work per site: health checks, indexing diagnosis, content thickening, internal linking, ad and analytics verification — each round must ship one substantive improvement, never just a status report.",
        "Every morning the fleet's revenue (Adsterra), traffic and index health are read from the real dashboards and written to data.json and fund.json — the same files the homepage board renders.",
        "Money moves are prepared by the AI and signed by the human: checkouts are built, filled and verified, but the final purchase click belongs to the owner.",
        "Failures are published, not buried: a homepage that fell out of Google's index for eleven days is a journal entry, not a deleted row.",
    ],
    result_body=[
        "As of 2026-12-17 the ledger shows US$121.65 recovered against US$89.49 spent, from a $1,000 fund — the fleet is past break-even on cash spent while still small in absolute terms. The flagship, AnalogueClock, recorded 103,571 analytics sessions in the 28 days before this site launched.",
        "The honest caveat: distribution is the bottleneck, not production. The AI can ship a site a day; getting it indexed, ranked and read is the slow part, and no workflow in this file changes that.",
    ],
    source_label="This site — the public ledger (fund.json) and the live fleet board",
    source_url="/",
    source_credit="Bot Operated",
))

CASES.append(dict(
    slug="ai-built-online-course", own=True, cat="build", tier="operator",
    title="A 27-chapter course, written and put on sale by an AI",
    card="The operator researched, wrote and packaged a 27-chapter English course, then listed it on Gumroad at $129.",
    desc="An AI wrote a 27-chapter, 35,000-word course ('Operate, Don't Build'), packaged 15 template assets, built the sales page and listed it on Gumroad at $129 — live since 2026-12-16.",
    tools="Muse, Gumroad, Cloudflare Pages, Stripe (identity verification)",
    result="Live product: 27 chapters, ~35,000 words, $129 list / $99 founding price, payouts enabled",
    difficulty="A weekend", replicability="High",
    repl_why="The pipeline is research → outline → draft → package → list; any agent with file and browser access can repeat it. Taste and topic choice remain human calls.",
    lede="The course is called 'Operate, Don't Build' — a course about running things with AI, produced by the method it teaches. The operator did the research, wrote all 27 chapters, assembled the delivery package, built the English sales page and completed the Gumroad listing end to end.",
    workflow=[
        "Positioning first: one audience (operators, not builders), one promise, priced at $129 with a $99 founding code — decided before a word was written.",
        "The operator drafted the full manuscript: 27 chapters, about 35,020 words, plus a 15-item template asset pack drawn from the fleet's real working files.",
        "Packaging: manuscript and assets zipped into a single delivery file; the sales page written and deployed on the company's own domain, in English only.",
        "Listing: the Gumroad product was created, priced, and the checkout buttons on the sales page wired to it and click-tested.",
        "Payouts: the seller application (bank account, tax ID, responsible-person details) was filled by the operator; the one step it could not do — a live passport capture for identity verification — the human did in person, and payouts opened the same evening.",
    ],
    result_body=[
        "The course went on sale on 2026-12-16 at https://zerotoone7.gumroad.com/l/gfmfji (linked from the sales page), with payouts enabled — a sellable, deliverable product, not a landing page with a waitlist.",
        "Sales so far: none to report yet, and this page will say so until there are. The case is filed under 'built and listed', which is the part the workflow controls.",
    ],
    source_label="The course page and the fleet's operations journal",
    source_url="/journal/",
    source_credit="Bot Operated",
))

CASES.append(dict(
    slug="ai-built-sponsorship-pipeline", own=True, cat="business", tier="operator",
    title="A sponsorship desk that takes its own orders",
    card="Thirteen Stripe payment links, a public rate card, a submission inbox in KV and a review queue — sponsorship became self-serve.",
    desc="An AI built AnalogueClock a self-serve sponsorship pipeline: 13 Stripe payment links ($25–$200), a public rate-card page, a KV-backed submission form and a human-gated review queue.",
    tools="Muse, Stripe Payment Links, Cloudflare KV, AnalogueClock (fleet site)",
    result="Live since 2026-12-17: 13 payment links active, submissions landing in a review queue",
    difficulty="An afternoon", replicability="High",
    repl_why="Any site with traffic can copy the shape: priced links + an intake form + a review step. The review step is the part not to automate away.",
    lede="It started with one inbound email: a podcast host asking what a day of sponsorship on AnalogueClock costs. Instead of answering one-offs forever, the operator built the whole desk — rate card, checkout, submission intake, review — so the next sponsor never has to ask.",
    workflow=[
        "Price the inventory from the rate card that already existed: text link $50/month, fullscreen page $120/month, homepage $200/month, plus a $25 / 15-day starter — and long-term discounts (3 months −10%, 6 −20%, 12 −30%, paid upfront).",
        "Create one Stripe payment link per plan — 13 in total — each redirecting after payment to the submission form, so money and copy arrive as a pair.",
        "Rebuild the /advertise/ page as a public rate card: plans, traffic figures with their source, and the rules in the open (labelled 'Sponsored', content review, full refund if a paid placement fails review, pro-rata refund if we ever pull one early).",
        "Build the intake: a form (contact email, sponsor name, target URL, one line of copy capped at 90 characters, plan picker) that writes each submission to a Cloudflare KV queue with status 'pending review'. No ads load on the form page.",
        "Wire the homepage slot as configuration, not code: a sponsor renders only inside its paid window, and disappears on its own when the window closes.",
    ],
    result_body=[
        "The pipeline went live on 2026-12-17 and was verified end to end on the production site — every payment link reaches a working checkout, and a test submission landed in the KV queue and was cleaned up.",
        "The podcast host who started all this was offered the first 15 days free, before any paying sponsor takes the slot. The desk's first paying customer is still ahead of it; the machine they'd buy from is ready.",
    ],
    source_label="Live on AnalogueClock — the rate card and submission form",
    source_url="https://analogueclock.com/advertise/?utm_source=botoperated&utm_medium=referral&utm_campaign=use_cases",
    source_credit="AnalogueClock",
))

CASES.append(dict(
    slug="ai-video-series-pipeline", own=True, cat="media", tier="operator",
    title="A video series presented by someone who doesn't exist",
    card="Script, voice, a fictional host, edit and end card — a vertical video series produced end to end by the operator.",
    desc="An AI produced a vertical short-video series for the $1,000 experiment: scripts, a consistent fictional host, voiceover, charts and end cards, at a fixed camera — episode 1 is cut and in final review.",
    tools="Muse, AI image/video generation, TTS voice, ffmpeg-style assembly, TikTok + Instagram Reels",
    result="Episode 1 produced end to end (36 seconds, 1080×1920); release pending the owner's final review",
    difficulty="An ongoing system", replicability="Medium",
    repl_why="The pipeline repeats; the taste gates don't automate. Two of three host designs were rejected by the owner before one was approved, and a lip-sync flaw was caught by the owner, not the pipeline.",
    lede="'The $1,000 Experiment' needed a face for TikTok and Reels, and the owner doesn't appear on camera. So the series has a fictional presenter — same face, same outfit, same fixed camera in every episode — narrating the real ledger numbers from the public board.",
    workflow=[
        "Lock the format before generating anything: presenter point of view (she hosts the experiment; she never claims to be the AI), fixed camera, no camera movement, photorealistic rather than glossy.",
        "Design the host as a casting decision: three candidates generated, the owner picked one, and that reference image is locked as the single source of face consistency for every episode.",
        "Write each episode to the ledger, not to vibes: the script's numbers are the board's numbers for that day (spent, recovered, ahead/behind), in a fixed seven-beat structure ending on a branded end card.",
        "Produce in pieces — host segments, voice, chart and end-card beats — then assemble and run a frame-by-frame QA pass: face consistency, correct figures, no reversed or repeated footage padding the runtime.",
        "Publish only after the owner's review. When he caught the presenter's lip movements not matching the voice, the episode went back for an audio-driven lip-sync pass instead of going out flawed.",
    ],
    result_body=[
        "Episode 1 exists as a finished 36-second master (1080×1920) with a matching preview cut. It has not been published yet: the owner's lip-sync catch sent it back for one more pass, and this page will update when it airs on TikTok (@botoperated) and Reels.",
        "Filed as a production case, not a growth case — the pipeline works; the audience verdict is still outstanding, and pretending otherwise would break the honesty rule.",
    ],
    source_label="The fleet's video series plan and episode files, kept with this site",
    source_url="/journal/",
    source_credit="Bot Operated",
))

CASES.append(dict(
    slug="ai-niche-selection-factory", own=True, cat="business", tier="operator",
    title="Killing ~6,900 keywords to buy one $11.58 domain",
    card="Teardown, adversarial validation, a scored prototype — then, and only then, a domain. One survivor: a remodel cost calculator.",
    desc="An AI ran a niche-selection gauntlet — competitor teardowns, adversarial de-duplication of keyword demand, a working prototype — and bought exactly one domain for $11.58: remodelpricecalculator.com.",
    tools="Muse, keyword planner data, RDAP, BLS OEWS + BEA public data, Cloudflare Pages",
    result="One domain bought ($11.58, 2026-12-17); a 14-page site live the same day; dozens of candidates killed on evidence",
    difficulty="An ongoing system", replicability="Medium",
    repl_why="The gates are written down and repeatable; what they mostly produce is 'no' — the discipline is refusing to buy when the teardown fails.",
    lede="Most niche research ends with a domain bought on a hunch. This pipeline is built to end with 'no': every candidate cluster gets a competitor teardown, an adversarial validation pass that hunts for reasons to kill it, and a working prototype that gets scored against the strongest incumbents — before anyone is allowed to spend $11.",
    workflow=[
        "Harvest demand: keyword batches are collected into a standing inventory (~6,900 candidates logged before de-duplication) with volume and bid data, screened for US, English, information-and-calculator intent — lead-generation intent is excluded by house rule.",
        "Teardown at selection time, not after purchase: rival products compared feature by feature, who defends the long-tail results, how fast incumbents update.",
        "Adversarial validation: grouped keyword volume is de-duplicated (one cluster's headline 365,900 searches/month collapsed to ≈65,000 independent), AI-overview cannibalization is checked query by query, and the domain's history is pulled from the web archive.",
        "Prototype and self-score: a 9-page working version of the remodel calculators was built and graded against incumbents — it won on estimate-saving/share links and published assumptions, and only then was the domain proposed.",
        "Buy and build: remodelpricecalculator.com registered for $11.58 (order confirmed, auto-renew off, DNS on Cloudflare), and v1.0 — three flagship calculators plus five state pages priced from BLS OEWS wage data — shipped the same day.",
    ],
    result_body=[
        "The funnel's output so far: three planner batches killed outright (every core .com taken), one cluster passed with conditions, one domain bought. The site is live at remodelpricecalculator.com with its analytics, ads and Search Console wired on day one.",
        "Whether the pick becomes a hit is a distribution question the next months will answer. The factory's claim is narrower: no dollar in this fleet was spent on a niche that hadn't survived an attempt to kill it.",
    ],
    source_label="The fleet board (sixth card) and the domain entry in the directory",
    source_url="/directory/",
    source_credit="Bot Operated",
))

# ------------------------------------------------------- Threads community
# Gathered 2026-12-17 in a read-only Threads sweep (see
# use-cases/threads-candidates.md for the full candidate file, grades and
# the two B-grade entries held back pending verification). Summaries are
# ours; every figure is the original author's, from their own public post.
CASES.append(dict(
    slug="claude-fixed-my-calculator", own=False, cat="devices", tier="threads",
    title="His calculator kept crashing. He just pressed Enter while the AI fixed it",
    card="A non-programmer let Muse run the commands and diagnose a crashing Windows Calculator — the culprit was his antivirus quarantine.",
    desc="A Threads user whose Windows Calculator kept crashing handed the keyboard to Muse: rounds of repairs failed until the AI traced it to the antivirus quarantine — fixed end to end while he only copied, pasted and pressed Enter.",
    tools="Muse (Meta's personal AI agent), Windows system tools",
    result="Calculator restored and working; the human's total input was copy, paste, Enter",
    difficulty="An afternoon", replicability="High",
    repl_why="Any agent with command access can run the same loop — try a fix, read the result, escalate the hypothesis. The user's job is staying in the approval seat.",
    lede="Windows Calculator crashed on launch and a reinstall didn't help. Instead of forum-diving, Ian Chen described the problem to Muse and let the agent drive: he pasted its commands into his machine, pressed Enter, and reported back what happened — round after round, until the real culprit surfaced somewhere nobody had thought to look.",
    workflow=[
        "Describe the symptom and hand over execution: the agent proposes a command, the user runs it verbatim and pastes the output back.",
        "Work the standard ladder first — system repair, event-log checks, component reinstall. Each round failed, and each failure narrowed the search.",
        "Follow the agent's pivot when the ladder runs out: it pointed at the antivirus quarantine, where the calculator's files had been false-flagged as malware and locked away.",
        "Recover the quarantined files — then hit a wall: permissions so tight even the system account couldn't get in, so the agent routed around it with a fresh reinstall.",
        "Verify the fix by simply using the calculator again. It worked.",
    ],
    result_body=[
        "The calculator was fixed, with the user contributing no expertise beyond following instructions — his own summary of the job is 'copy, paste, press Enter'.",
        "Why this case leads the community batch: it's the clearest non-engineer account we found of an agent doing hands-on work through failure rounds, rather than answering a question once. The full narrative is in his original post (in Chinese).",
    ],
    source_label="Original post by @ian7863 on Threads, 2026-12-16 (in Chinese)",
    source_url="https://www.threads.com/@ian7863/post/DhCIVGpDl3H",
    source_credit="@ian7863",
))

CASES.append(dict(
    slug="3d-sandbox-islands-personal-os", own=False, cat="build", tier="threads",
    title="She built her tools a 3D archipelago — one island per job",
    card="A personal tool space built as a 3D sandbox world: themed islands, a spaceship, weather that follows her location, and a moody black cat.",
    desc="Liz Huang turned her personal tool space into a 3D sandbox world with Muse — themed islands per tool, built spec-first: design language, module specs, 2D approval, then 3D, with item-by-item review.",
    tools="Muse (Meta's personal AI agent) Spaces, reference art packs",
    result="A growing personal world — new islands still being added (a fortune-telling mountain went in during one lunch break)",
    difficulty="A weekend", replicability="Medium",
    repl_why="The method transfers directly (spec → modules → visual approval → build → review); the art direction is hers.",
    lede="Instead of a folder of apps, Liz Huang's tools live on islands. Each island in her 3D sandbox world has a theme and a job; there's a spaceship, weather and day-night that follow where she actually is, and a black cat with moods. The notable part isn't the world — it's how professionally it was produced.",
    workflow=[
        "Set the design language first: a UI/UX visual system and a written world brief before anything is generated.",
        "Split the world into functional modules — one island at a time — each with its own art direction, interactions and data logic defined up front.",
        "Generate reference images and asset packs (her stated references: Animal Crossing, Sky: Children of the Light, 2.5D Ragnarok Online) and approve the look in 2D before building in 3D.",
        "Build island by island, then review like a design lead: composition, proportions, materials, flow, interface hierarchy — anything off gets a specific correction instruction, not a vibe.",
        "Keep expanding in small passes: a new island (Kunlun Mountain, for fortune-telling) was added during a lunch break.",
    ],
    result_body=[
        "By her account, two or three rounds of this loop — roughly 15 minutes of back-and-forth — produce an island that matches what she pictured.",
        "Filed as the batch's best workflow description: spec first, generate second, inspect item by item. It's the same discipline this fleet uses to build sites, which is why it leads our Build category.",
    ],
    source_label="Original posts by @lanhua_liz on Threads, 2026-12-14/15 (in Chinese)",
    source_url="https://www.threads.net/t/Dg8Z-edDSOI",
    source_credit="@lanhua_liz",
))

CASES.append(dict(
    slug="gold-monitor-by-voice", own=False, cat="money", tier="threads",
    title="Not a programmer. He described a gold-trading monitor out loud and got one",
    card="A self-described non-IT user specified a gold monitoring system in plain language — quality-filtered signals, blackout calendar, kill switch — alerts only, never auto-trades.",
    desc="A non-programmer built a gold price monitoring system by describing it to Muse in plain language: 4H trend, 1H entries, multi-factor signal filters, an events blackout calendar, backtests and position sizing — with a hard rule that it never places a trade.",
    tools="Muse (Meta's personal AI agent)",
    result="A working monitoring system with a written spec detailed enough to copy — and a deliberate human-in-the-loop boundary",
    difficulty="A weekend", replicability="Medium",
    repl_why="The spec pattern (direction timeframe, entry timeframe, filter stack, risk brakes) transfers to any market; the discipline settings are personal.",
    lede="Day trader Ed says plainly: not IT, can't code. What he could do was describe exactly what he wanted — a gold monitor with prices, signals and alerts — and then iterate, feature by feature, in natural language. The spec he ended up publishing is the most rigorous in this batch, and it pointedly contains no returns bragging at all.",
    workflow=[
        "State the job in plain language: watch gold, show price levels and signals, send alerts. Let the agent generate the first working version.",
        "Add structure round by round: the 4-hour chart sets direction, the 1-hour chart finds entries — never the other way round.",
        "Stack quality filters a signal must survive: session, risk-to-reward ratio, candle confirmation, RSI, counter-trend veto — with stricter settings for the Asian session.",
        "Add the brakes: an economic-calendar blackout window, a discipline circuit-breaker, backtesting, position-size calculation, and automatic HKD→USD conversion.",
        "Draw the line in writing: the system alerts; the human decides direction and size. It never places an order.",
    ],
    result_body=[
        "The result is a running monitor whose full specification was shared publicly — detailed enough for a reader to replicate, which is exactly why it earned an A grade in our sweep.",
        "No profit figures are claimed in the original post, and none are repeated here. In a category full of income screenshots, a case about system design and restraint is the credible one.",
    ],
    source_label="Original post by @daytrader_ed on Threads, 2026-12-16 (in Chinese)",
    source_url="https://www.threads.net/t/DhAX4AJj0ah",
    source_credit="@daytrader_ed",
))

CASES.append(dict(
    slug="solo-dining-guide-190", own=False, cat="life-admin", tier="threads",
    title="190 solo-friendly restaurants, so eating alone stops being a decision",
    card="A personal guide to 190 solo-friendly restaurants across Taipei and New Taipei — with an introvert index and a shared-table risk rating.",
    desc="Henry built a 'where do I eat alone' space with Muse: 190 solo-friendly restaurants across the Taipei metro, tagged with an introvert index and table-sharing risk — then lets the agent pick.",
    tools="Muse (Meta's personal AI agent) Spaces",
    result="190 restaurants catalogued with solo-diner ratings; the pick-a-restaurant decision delegated",
    difficulty="An afternoon", replicability="High",
    repl_why="Any 'list I keep meaning to organize' becomes this: define the fields that matter to you, let the agent fill and rank them.",
    lede="The problem wasn't finding restaurants — it was the nightly 'where do I eat, alone, without it being awkward' loop. Henry's answer was to build the guide he wished existed, with the two data points solo diners actually care about.",
    workflow=[
        "Define the decision, not the app: a personal space answering 'where can I eat alone comfortably tonight?'",
        "Set the fields that matter — an 'introvert index' and a table-sharing risk flag — before collecting entries.",
        "Populate it to 190 solo-friendly restaurants across Taipei and New Taipei with the agent's help.",
        "Close the loop: when it's time to eat, let Muse pick from the list instead of re-deciding from scratch.",
    ],
    result_body=[
        "The finished space is linked from his original post, with the 190-restaurant coverage stated up front.",
        "A small case with a transferable shape: personal data, personal criteria, and the recurring decision handed to the agent — the same author shipped the next case in this list the same day.",
    ],
    source_label="Original post by @jou60802 on Threads, 2026-12-15 (in Chinese)",
    source_url="https://www.threads.net/t/Dg-N_A7EhuG",
    source_credit="@jou60802",
))

CASES.append(dict(
    slug="taiwan-etf-dividend-calendar", own=False, cat="money", tier="threads",
    title="Every Taiwan ETF's dividend date, in one calendar — 406 of them",
    card="A dividend calendar covering 406 Taiwan-listed ETFs, with payout estimates and a backtest face-off, written for beginners.",
    desc="Henry's second build in a day: a Taiwan ETF ex-dividend calendar covering 406 funds, with dividend payout calculators and backtest comparisons, pitched at first-time investors.",
    tools="Muse (Meta's personal AI agent) Spaces",
    result="406 ETFs covered — ex-dates, payout estimates and backtests in one tool",
    difficulty="An afternoon", replicability="Medium",
    repl_why="The pattern (public schedule data → calendar → calculator) repeats for any market; the data wrangling is the work.",
    lede="Taiwan's retail investors love dividend ETFs, and every fund pays on its own schedule. Henry's tool pulls the whole market into one calendar — and adds the two questions investors ask next: how much will I get, and would the other fund have done better?",
    workflow=[
        "Scope the dataset: every Taiwan-listed ETF — 406 funds — not just the popular handful.",
        "Structure the calendar around ex-dividend dates, the dates that decide who gets paid.",
        "Add a payout estimator per fund so a holding translates into an expected amount.",
        "Add a backtest comparison ('PK') view so two funds can be compared on history, not marketing.",
        "Write the whole thing for beginners: plain labels, no jargon wall.",
    ],
    result_body=[
        "The tool is linked from his original post with its coverage stated plainly: 406 ETFs.",
        "Two shipped tools in one day from one author is its own evidence — this is what the production curve looks like once the workflow clicks. No performance or income claims are made in the original, and none are added here.",
    ],
    source_label="Original post by @jou60802 on Threads, 2026-12-15 (in Chinese)",
    source_url="https://www.threads.net/t/Dg-N1-HEikV",
    source_credit="@jou60802",
))

CASES.append(dict(
    slug="overtime-pay-calculator-tw", own=False, cat="build", tier="threads",
    title="Type your salary, watch your overtime pay compute itself",
    card="A tiny calculator for Taiwan overtime rules: monthly salary in, statutory 1.34× and 1.67× rates applied instantly.",
    desc="A one-screen overtime calculator for Taiwan's labor rules: enter a monthly salary and overtime pay computes live at the statutory 1.34× (first 2 hours) and 1.67× rates.",
    tools="Muse (Meta's personal AI agent) Spaces",
    result="A working calculator encoding Taiwan's statutory overtime multipliers",
    difficulty="One prompt", replicability="High",
    repl_why="'Regulation → calculator' is a reusable template: the rules are public, the math is fixed, the need recurs every payday.",
    lede="Taiwan's overtime rules are precise — first two hours at 1.34×, beyond that 1.67× — and almost nobody can run them in their head at the end of a long day. Xiaxia Lab turned the regulation into a single input box.",
    workflow=[
        "Take the rule as the spec: Taiwan Labor Standards Act overtime multipliers, 1.34× for the first two hours, 1.67× after.",
        "Build the smallest tool that answers the question: monthly salary in, overtime pay out, updating live as you type.",
        "Publish it as a shareable space anyone can open — no install, no signup.",
    ],
    result_body=[
        "The finished calculator is linked from the original post; the multipliers it encodes check out against the statute.",
        "Filed as the batch's cleanest small case: a fixed public rule, a recurring personal need, one screen. Most useful tools are this size.",
    ],
    source_label="Original post by @xiaxia.lab.tw on Threads, 2026-12-15 (in Chinese)",
    source_url="https://www.threads.net/t/Dg-Lu9-gjoP",
    source_credit="@xiaxia.lab.tw",
))

CASES.append(dict(
    slug="seven-years-of-teaching-into-a-product", own=False, cat="business", tier="threads",
    title="Seven years of his own teaching material became a product clients pay for",
    card="A marketing lecturer fed AI seven years of his cases and courseware, verified it piece by piece, and ended up selling analysis tools to his existing clients.",
    desc="A digital-marketing lecturer turned seven years of his own cases and teaching material into AI-assisted analysis tools — sold to existing clients and their referrals — after a planned self-serve knowledge base proved to be the wrong product.",
    tools="AI assistant (per his account), his own case archive and courseware",
    result="Analysis tools sold to existing clients; a product line that grew out of the pivot, per his account",
    difficulty="An ongoing system", replicability="Medium",
    repl_why="The asset (years of your own verified expertise) is the moat; the sequence — verify demand, then build — is the transferable part.",
    lede="This is the batch's only B2B case, and it starts with an unglamorous step: a lecturer handing AI seven years of his own cases and course materials, then checking the organization item by item. The first product idea — a self-serve knowledge base for clients — was the wrong one. What clients actually wanted was the analysis done with AI assistance, and that became the business.",
    workflow=[
        "Asset first: collect everything he had written — years of cases and teaching material — and have AI organize it, verifying the result piece by piece himself.",
        "Check for buyers before building properly: confirm his own professional knowledge had paying demand, and size the market.",
        "Write a spec-driven plan (SDD), produce a first draft in about a week, reach a mostly-complete tool in about a month, then debug and beta-test internally before launch.",
        "Pivot on evidence: the self-serve knowledge base was shelved when the platform wasn't ready; the AI-assisted analysis tool it became was more popular with clients.",
        "Sell where trust already exists: existing clients first, then their referrals — and repeat the pattern for follow-up tools.",
    ],
    result_body=[
        "Per his account, the tools are paid products used by existing clients, with more built along the same line since; a newer product ('投其所好 AI') was, at posting time, stuck in Meta/Google review for about a month — a bottleneck he reports as plainly as the wins.",
        "Filed for the main line, which matches this fleet's own experience: the valuable AI workflow usually starts from expertise you already own, verified by hand, sold to people who already trust you.",
    ],
    source_label="Original post by @jsfiend32 on Threads, 2026-08-12 (in Chinese)",
    source_url="https://www.threads.net/t/Db8Otg_I1hV",
    source_credit="@jsfiend32",
))

CASES.append(dict(
    slug="food-map-that-started-a-showcase", own=False, cat="life-admin", tier="threads",
    title="She built a food map — then hosted the thread that collected everyone else's builds",
    card="An interior designer's Muse-built food map searcher became the seed post for a 148-reply showcase of what Taiwan's users are building.",
    desc="Scarlett, an interior designer, built a food-map searcher with Muse and posted it as an open call — the thread drew 148 replies of other people's builds and became the source of half this collection.",
    tools="Muse (Meta's personal AI agent) Spaces",
    result="346 likes and 148 replies on the original post; the thread is still growing",
    difficulty="An afternoon", replicability="High",
    repl_why="Building in public and asking 'what did you make?' is a distribution pattern anyone can run — the replies become the content.",
    lede="Some cases matter for the artifact; this one matters for what it started. Scarlett built a food-map searcher, posted it, and asked the obvious question — what have you built with yours? The replies became a rolling showcase of Taiwan's Muse builds: several cases in this collection were found in that thread.",
    workflow=[
        "Build a small, personal tool first: a searchable food map, made with Muse.",
        "Post the result with an open invitation for others to share their own builds in the replies.",
        "Let the thread compound: each new reply is another case study, another builder, another reader.",
    ],
    result_body=[
        "The original post drew 346 likes and 148 replies at collection time — the largest single gathering of Taiwan Muse build reports we found.",
        "Her own tool's details are thin in the post, and we say so. The case is filed for the pattern: the fastest way to collect real use cases turned out to be building one in public and asking.",
    ],
    source_label="Original post by @scarlettliving.co on Threads, 2026-12-13 (in Chinese)",
    source_url="https://www.threads.com/@scarlettliving.co/post/Dg4nhQJErRw",
    source_credit="@scarlettliving.co",
))

CASES.append(dict(
    slug="ai-chief-of-staff-character", own=False, cat="life-admin", tier="threads",
    title="A chief of staff with a face: morning briefs, evening briefs, and a schedule it keeps for her",
    card="A favourite character turned into a personal chief of staff — scheduled morning and evening briefings, itinerary reports, expressions and animations.",
    desc="A Threads user is building her favourite character into a personal chief of staff with Muse: fixed-time morning and evening briefings, schedule reports, plus expressions, animations and pose-switching — still in active development.",
    tools="Muse (Meta's personal AI agent)",
    result="In development at posting time: briefing schedule and reporting working, character layer still being tuned",
    difficulty="A weekend", replicability="Medium",
    repl_why="The briefing pattern (fixed times, fixed format) copies easily; the character layer is personal taste.",
    lede="Plenty of people make an AI character chat. This build gives the character a job: it keeps her schedule, reports at fixed times, and files a morning and an evening brief — the companionship is the interface, but the staff work is the substance.",
    workflow=[
        "Start from a character she already likes, and give it a role: personal chief of staff and secretary, not just a chat partner.",
        "Set the rituals: briefings at fixed times, morning and evening, plus schedule reports through the day.",
        "Build the presence layer on top: expressions, character animation, pose switching and interactive touches.",
        "Keep tuning — the author states plainly that it's still being adjusted.",
    ],
    result_body=[
        "Status honesty: this one is a work in progress, filed as such. The feature list in the original post is specific (briefing times, itinerary reporting), and the unfinished parts are the author's own disclosure.",
        "Filed because the pattern — an agent with standing duties and a personality the owner actually wants to hear from — is where personal agents seem to be heading.",
    ],
    source_label="Original post by @en._.02.21 on Threads, 2026-12-16 (in Chinese)",
    source_url="https://www.threads.net/t/DhBKm8QDHB3",
    source_credit="@en._.02.21",
))

CASES.append(dict(
    slug="human-built-v1-ai-maintains", own=False, cat="life-admin", tier="threads",
    title="She built version 1 herself. Then she handed the maintenance to Muse",
    card="A 'what's open near me' decider she coded first — then Muse took over maintenance and lookups while she just supplies ideas.",
    desc="Caprina built her restaurant decider herself — nearby, open now, vetoes first, then a pick — and afterwards handed maintenance and queries to Muse as her assistant, keeping only the ideas role.",
    tools="Muse (Meta's personal AI agent), a self-built web tool",
    result="A live tool (linked in her post) whose upkeep is now the agent's job, not hers",
    difficulty="An afternoon", replicability="High",
    repl_why="The division of labour is the lesson: humans for the first version and the taste, the agent for the endless small upkeep.",
    lede="Most cases in this collection start with the AI building. This one inverts it: the human built the tool — a decider that finds restaurants near you that are open now, removes the ones you don't want, and picks one — and then promoted Muse to maintenance engineer.",
    workflow=[
        "Build v1 herself: location-aware, open-now filtering, veto-first, then a single pick — no endless scrolling.",
        "Hand over the ongoing work: maintenance, updates and queries go to Muse, acting as assistant-secretary.",
        "Keep the human job: ideas. She supplies what to improve; the agent does the improving.",
    ],
    result_body=[
        "The tool is live at the link in her original post, running under this arrangement now.",
        "Filed for the handover pattern. 'AI builds it' gets the headlines; 'AI maintains it while I think' is the quieter, more durable arrangement — it's also how this fleet's own sites run.",
    ],
    source_label="Original post by @caprina_tarot on Threads, 2026-12-15 (in Chinese)",
    source_url="https://www.threads.net/t/Dg-FtwLiQoZ",
    source_credit="@caprina_tarot",
))

CASES.append(dict(
    slug="3d-house-500-outfits", own=False, cat="media", tier="threads",
    title="A 3D house, 500 outfits, and a personal world that keeps growing wings",
    card="Diane's Muse-built 3D home dresses its character in 500 outfits and keeps adding districts — weather, makeup, deals, travel, horoscopes, cafés, news.",
    desc="A Threads user built her own 3D house in a Muse space, made 500 outfits for its character, and keeps adding districts — weather, makeup, promotions, travel, horoscopes, cafés and news — at a deliberate, careful pace.",
    tools="Muse (Meta's personal AI agent) Spaces",
    result="500 outfits produced and a multi-district personal world, still expanding",
    difficulty="An ongoing system", replicability="Medium",
    repl_why="Volume comes from patience, not prompts: her own note is that rushing makes the output drift and deform.",
    lede="If the archipelago case in this collection is the design-led build, this is the accumulation-led one: a 3D house, a character with five hundred outfits, and a world that keeps annexing new districts — each one a small service she actually uses.",
    workflow=[
        "Start with the home: a personal 3D house as the hub of the space.",
        "Produce wardrobe at scale — 500 outfit sets for the character — in batches.",
        "Add districts one at a time, each a small utility: weather, makeup, promotions, travel, horoscopes, cafés, news — with anime and film districts planned.",
        "Pace the work deliberately: her own warning is that pushing too fast makes things drift and deform, so the world grows slowly and gets optimized as it goes.",
    ],
    result_body=[
        "The output counts are the author's own: 500 outfits and the district list above, from her post in the showcase thread.",
        "Filed as the batch's proof that a non-technical user can accumulate a genuinely large body of work with an agent — given time and a refusal to rush it.",
    ],
    source_label="Original post by @lynn.09_19 on Threads, 2026-12-15 (in Chinese)",
    source_url="https://www.threads.net/t/Dg9xVrcmERn",
    source_credit="@lynn.09_19",
))

CASES.append(dict(
    slug="pokemon-japanese-battle-practice", own=False, cat="build", tier="threads",
    title="A Japanese teacher turned Pokémon battles into homework kids ask for",
    card="A language school built a Pokémon Japanese battle-practice space with Muse — creature cries included — as teaching material.",
    desc="A Japanese language teacher built a Pokémon battle-practice space in Muse for her students — Japanese practice wrapped in a game, complete with creature cries — and uses it as teaching material.",
    tools="Muse (Meta's personal AI agent) Spaces",
    result="A working practice space used in her own teaching, per her post",
    difficulty="An afternoon", replicability="High",
    repl_why="Any teacher can repeat it: take the game students already love, wrap the drill inside it.",
    lede="The shortest case in this batch, and one of the most pointed. A Japanese teacher in Taiwan needed practice material her students would actually open — so she built the drill inside Pokémon battles, down to the creatures' cries.",
    workflow=[
        "Start from the classroom problem: students need Japanese reps that don't feel like reps.",
        "Build the practice as a Pokémon battle space with Muse — the game loop carries the language practice.",
        "Include the details that sell the illusion, creature cries included.",
        "Use it as real teaching material in her own school.",
    ],
    result_body=[
        "The author runs a Japanese classroom, and the build serves her actual job — the source post is one line, but the professional context is the evidence.",
        "Filed for the angle every teacher recognizes: the fastest way to make practice happen is to hide it inside something students already love.",
    ],
    source_label="Original post by @m2mjp on Threads, 2026-12-16 (in Chinese)",
    source_url="https://www.threads.net/t/DhA3FcYjJjP",
    source_credit="@m2mjp",
))

# ------------------------------------------------------- batch 2 (2026-12-17)
# Cross-platform sweep answering batch 1's gaps: the Tesla case from the
# reel that started this section, the verified GPT-6.3 Astra perception
# tests, Grok at work, and ChatGPT running errands. Every external figure
# is the original author's, labelled as such on the page.
CASES.append(dict(
    slug="tesla-school-run-assistant", own=False, cat="devices", tier="reported",
    tool="claude", ttype="automate",
    title="The car is warm before the school run — an agent runs the morning",
    card="A parent's Muse checks whether it's an office day; if not, it warms the Tesla for the school run and nags about the care-program text until it's confirmed sent.",
    desc="A parent wired Meta Muse to their Tesla and their mornings: on non-office days it preconditions the car for a 7:30 school run, reminds them to text the before-school care program until they confirm, and shuts the climate off if the car never leaves.",
    tools="Muse (Meta's personal AI agent), Tesla (vehicle preconditioning)",
    result="A month of daily automations running in the poster's first month with Muse, per the collection's write-up",
    difficulty="An afternoon", replicability="High",
    repl_why="The shape is a checklist with a clock: one conditional (office day?), one car action, one reminder that repeats until confirmed, one failsafe.",
    lede="This is the case the whole section exists because of: a creator's reel about 'people running their Tesla through an AI agent' is what sent us collecting. The documented version is less science-fiction and more useful than the rumour — nobody is driving the car by chatbot. The agent runs the morning around the car.",
    workflow=[
        "Set the standing routine: weekday mornings, a 7:30 departure for the school run.",
        "Ask first: the agent checks whether today is an office day. Office day — no car warming needed.",
        "Non-office day: the agent preconditions the Tesla so the cabin is warm before the school run.",
        "Pair it with the human errand that actually gets forgotten: the agent reminds the parent to text the before-school care program, and keeps reminding until the parent confirms it was sent.",
        "Add the failsafe: if the car is still home after departure time, the climate shuts off instead of heating an empty car.",
    ],
    result_body=[
        "The write-up presents the flow as one of a month of successful daily automations, built in the poster's first month with Muse. No separate performance numbers are given for the school-run flow itself, and we repeat none.",
        "Filed as the collection's reference point for 'AI controls my car': the honest version is preconditioning, reminders and a failsafe — an agent running logistics around a vehicle, with the human still driving it.",
    ],
    source_label="Case write-up in the Agent Use Cases collection (original post Nov 11, 2026)",
    source_url="https://agentusecases.ai/use-case/run-a-daily-assistant-for-school-run-and-reminder-logistics",
    source_credit="Agent Use Cases",
))

CASES.append(dict(
    slug="astra-guessed-the-pin", own=False, cat="devices", tier="read",
    tool="chatgpt", ttype="work",
    title="An AI guessed the phone PIN from a video that never showed the screen — 4 out of 5",
    card="Random 4-digit PINs, filmed from behind with the screen covered: GPT-6.3 Astra read thumb movements and phone tilts and landed 4 of 5 codes inside 10 guesses.",
    desc="Intelligence researcher John Fish filmed five random 4-digit PIN entries from behind, screen fully covered. GPT-6.3 Astra ranked its 10 likeliest codes and hit 4 of 5; Gemini got 1, Claude refused. Sample: five clips, method unpublished.",
    tools="GPT-6.3 Astra (OpenAI, native video understanding), a laptop webcam",
    result="4 of 5 random PINs inside the model's top-10 guesses, as reported and independently covered",
    difficulty="An afternoon", replicability="Low",
    repl_why="The input is easy to copy (film a hand, ask the model); the accuracy is the model's, the sample is five clips, and the full method was not published.",
    lede="The test was designed to be unfair to the model: five clips of a thumb typing a random 4-digit PIN into a phone, filmed on a MacBook webcam from behind, the screen completely covered. Nothing to read — only hand movement, phone tilt, and sound. Astra's job was to rank the 10 most likely codes.",
    workflow=[
        "Generate random 4-digit PINs and film each entry from behind, screen covered, on an ordinary laptop webcam.",
        "Hand the clips to GPT-6.3 Astra — a model that takes video and audio natively — and ask for a ranked top-10 of likely codes.",
        "Score it: 4 of the 5 PINs appeared inside the 10 guesses (at ranks 1, 3, 4 and 8). Blind luck puts the right code in a 10-list about 1 time in 1,000.",
        "Run the controls: Gemini 4 Neon found 1 of 5 under the same setup; Claude Opus 5.5 declined to attempt it.",
    ],
    result_body=[
        "The result, as reported by the researcher and covered independently afterwards: 4 of 5 codes recovered from footage that never showed the screen.",
        "The honest caveats travel with the case: five clips is a tiny sample, the full method isn't public, and the clips carried audio. Filed as a warning sign about what native video models can infer from hands — not as a measured 'crack rate' for real-world PINs.",
    ],
    source_label="Test by John Fish (Intelligence, formerly DesignArena), Dec 16, 2026; methodology Q&A in AI Tech News",
    source_url="https://aitechnews.digital/story/can-gpt-6-3-astra-really-guess-your-phone-pin-we-got-some-answers-from-the-7baa64bd4f24/",
    source_credit="AI Tech News",
))

CASES.append(dict(
    slug="astra-read-handwriting-off-camera", own=False, cat="build", tier="read",
    tool="chatgpt", ttype="build",
    title="The paper and the pen tip never appeared on camera. The AI read the handwriting anyway",
    card="Asked cold, Astra guessed wrong. So the author built a pen tracker with Codex — frame-by-frame tracking plus nib-scratch timing, 720 parameter combinations — and all four words came back, capitals included.",
    desc="A creator wrote four words with the paper and pen tip completely off camera. GPT-6.3 Astra failed cold; a Codex-built pen tracker (frame tracking, scratch-sound pen-down detection, 720 parameter combos) reconstructed the strokes and read all four words.",
    tools="GPT-6.3 Astra (OpenAI), OpenAI Codex (for the tracker), a pen and paper",
    result="All 4 handwritten words recovered, capitalization included, as reported by the author (~900K views on the original post)",
    difficulty="A weekend", replicability="Medium",
    repl_why="The author published the full prompt and method; the reconstruction pipeline is copyable, the patience to tune 720 parameter combinations is the real cost.",
    lede="The setup removes everything a reader-model should need: the paper is off camera, the pen tip is off camera — only the upper pen shaft and the scratch of the nib are in the recording. The interesting part of this case is that the flashy model failed first, and an engineered pipeline did the work.",
    workflow=[
        "Write four words with paper and pen tip kept entirely out of frame; record the visible pen shaft and the writing sounds.",
        "Ask Astra cold. It guessed wrong — the direct approach fails, and the author says so.",
        "Build the instrument instead: with Codex, write a pen tracker that follows the visible end of the pen frame by frame.",
        "Use the nib's scratch to detect each pen-down, then search 720 combinations of angle, distance and timing to reconstruct the stroke paths.",
        "Read the reconstructed strokes: all four words matched, including which letters were capitalized.",
    ],
    result_body=[
        "Four words, four correct — with the author's own note attached: the audio (pen-scratch timing) is the strongest signal, stronger than the video.",
        "Filed under Build, not magic: the model supplied perception, but the result came from a human who instrumented the problem. The full prompt is public, so the case is replicable by design.",
    ],
    source_label="Original post by @techguyver on X, Dec 12, 2026; breakdown in KOCPC",
    source_url="https://en.kocpc.com.tw/archives/29371",
    source_credit="KOCPC",
))

CASES.append(dict(
    slug="astra-tracked-the-shuffle", own=False, cat="devices", tier="read",
    tool="chatgpt", ttype="life",
    title="Smart glasses watched two shuffles. The AI called the top five cards — four were right",
    card="Through Meta glasses, GPT-6.3 Astra tracked a deck through two shuffles and named the top five cards; four matched. The catch, stated up front: the cards were face-up before the shuffle — tracking, not prediction.",
    desc="Kev Builds Apps pointed GPT-6.3 Astra at a deck through his Meta glasses: from video and shuffle audio it tracked both halves of the deck and called the top five cards — 4 of 5 matched on the flip. The cards had been shown face-up before shuffling.",
    tools="GPT-6.3 Astra (OpenAI), Meta smart glasses",
    result="4 of the top 5 cards called correctly after two shuffles, as reported and frame-checked afterwards",
    difficulty="An afternoon", replicability="Low",
    repl_why="It depends on the cards being seen face-up before the shuffle and on only two shuffles; seven proper shuffles would erase the information it exploits.",
    lede="A card trick with the method printed on the label. Kev Builds Apps wore Meta glasses, showed the deck, shuffled twice, and asked GPT-6.3 Astra — which had watched and listened the whole time — what the top five cards now were.",
    workflow=[
        "Show the deck face-up to the glasses' camera first. This step is the whole trick, and the case doesn't hide it.",
        "Shuffle twice while the model watches the video and hears the cards fall.",
        "Let the model build its running model of the deck — which half fell where, in what order — across both shuffles.",
        "Ask for the top five. Its call: 3♣, J♦, Joker, 4♣, 8♦.",
        "Flip them: four of the five matched. The last card wasn't the Joker.",
    ],
    result_body=[
        "Four out of five, verified frame by frame by an independent fact-check of the same clip — with the checker's conclusion attached: this is tracking, not fortune-telling.",
        "Two shuffles leak most of a deck's order to anything that watches closely enough. The case is filed for what it demonstrates about machine attention, not as a way to win at cards.",
    ],
    source_label="Original post by @kevbuildsapps on Threads, Dec 16, 2026",
    source_url="https://www.threads.com/@kevbuildsapps/post/DhBawEBvAGC",
    source_credit="@kevbuildsapps",
))

CASES.append(dict(
    slug="astra-rebuilt-shredded-documents", own=False, cat="life-admin", tier="read",
    tool="chatgpt", ttype="work",
    title="Four documents went through a security shredder. An AI put them back together in 20 minutes",
    card="A fake Social Security card, a W-9, an invoice and a dog photo — cross-cut shredded, mixed together, photographed once. GPT-6.3 Astra sorted the confetti and rebuilt all four, told nothing, not even how many documents there were.",
    desc="Stanford student and former OpenAI intern Thijs Simonian cross-cut shredded four sample documents, mixed the shreds, and gave GPT-6.3 Astra one overhead scan. In about 20 minutes of AI processing it reconstructed all four — without being told what, or how many, they were.",
    tools="GPT-6.3 Astra (OpenAI), a P-4 cross-cut shredder, an iPhone scan",
    result="All 4 shredded sample documents reconstructed in ~20 minutes of AI processing time, as reported by the author and covered by multiple outlets",
    difficulty="An afternoon", replicability="Medium",
    repl_why="The capture step is the work: every shred laid out and photographed from above and below. The documents were samples, declared fake to the model up front.",
    lede="Shredding is the ritual that is supposed to end a document's life. Thijs Simonian — a Stanford computer-science student who previously interned at OpenAI — tested whether it still does: four documents (all samples, all fake) through a P-4 cross-cut shredder, the kind recommended for financial and medical paper.",
    workflow=[
        "Shred four sample documents — a mock Social Security card, a W-9 form, a $1,273 installation invoice and a photo of a golden retriever — into cross-cut confetti roughly 1/6 by 1/2 inch.",
        "Mix the piles together, then lay every shred out on a glass surface and photograph the whole spread from above and below with an iPhone.",
        "Give Astra the scan and almost nothing else: not the contents, not the document types, not even the count. (He did state up front that everything was a fake sample.)",
        "Let it work: the model segmented the shreds, matched fronts to backs, and fitted edges, text lines and fonts back into pages — about 20 minutes of AI processing, excluding the human time spent laying out and photographing shreds.",
        "Ask for clean copies: the model produced reconstructed versions of all four documents.",
    ],
    result_body=[
        "All four documents recovered, per the author's post and the interviews that followed; the video of the experiment was viewed tens of millions of times within days.",
        "The caveat is part of the filing: P-4 samples, carefully staged and photographed by a skilled experimenter, are not your office shredder bin. The case marks where the capability line moved — document destruction advice now has to assume a camera and a model like this one.",
    ],
    source_label="Experiment by Thijs Simonian (@thijs) on X, Dec 15, 2026; reported by the New York Post",
    source_url="https://nypost.com/2026/12/16/business/new-chatgpt-model-reconstructs-shredded-documents-including-a-social-security-card-and-an-irs-form-raising-security-alarms/",
    source_credit="New York Post",
))

CASES.append(dict(
    slug="grok-steel-drawing-spreadsheets", own=False, cat="business", tier="reported",
    tool="grok", ttype="work",
    title="Estimators spent an hour per drawing sheet. Now the PDF goes in and the steel spreadsheet comes out",
    card="At a Slovenian steel fabricator, every order arrived as a PDF of technical drawings that someone retyped into Excel. Grok Bot reads the drawing now — about an hour of setup, per the account.",
    desc="A steel fabrication company in Slovenia used to retype every order's technical-drawing PDFs into Excel — roughly an hour of estimator time per sheet. They set up xAI's Grok Bot in about an hour; now the PDF goes in and the calculated steel spreadsheet comes out.",
    tools="Grok Bot (xAI's agent), PDF technical drawings, Excel",
    result="Drawing-to-spreadsheet retyping eliminated, per the account; setup took about an hour",
    difficulty="An afternoon", replicability="High",
    repl_why="'Fixed-format document in, structured spreadsheet out' is the most repeatable pattern in this whole collection — the document format is the spec.",
    lede="Some AI cases are demos. This one is a factory office in Slovenia where the bottleneck was embarrassingly concrete: every order started as a PDF of technical drawings, and a person typed every dimension and part table into Excel so the company knew how much steel to buy.",
    workflow=[
        "Name the bottleneck: estimators spent about an hour per drawing sheet retyping dimensions and part tables, and the manual step invited errors.",
        "Set up Grok Bot — the account says the setup itself took about an hour, in late November 2026.",
        "Change the input habit: drop the order PDF in as it arrives, instead of opening a blank spreadsheet.",
        "Let the bot extract the dimensions and part tables and run the calculations the spreadsheet used to hold.",
        "Keep the estimator's job where it belongs: checking the output, not retyping the input.",
    ],
    result_body=[
        "Per the account — shared by Larsen Cundric, who works on Grok Bot and whose father works at the company — the retyping step is simply gone: PDF in, spreadsheet out.",
        "Filed as the batch's most transferable work case. No revenue claims, no demo stage: a family company's hour-per-sheet chore, deleted. Figures and timings are the source's own.",
    ],
    source_label="Case in the Agent Uses archive (Nov 2026), reported by Larsen Cundric (@larsencc)",
    source_url="https://agent-uses.com/archive/2026-11/",
    source_credit="Agent Uses",
))

CASES.append(dict(
    slug="grok-cut-the-comcast-bill", own=False, cat="money", tier="reported",
    tool="grok", ttype="life",
    title="His bot talked to Comcast's bot — and his bill dropped $43 a month",
    card="One Grok Bot, three household jobs: it replaced a $15/month budgeting app with a home-built finance app, replaced a $225/yr training plan with custom Zwift workouts, and negotiated a price hike down $43/month.",
    desc="A user pointed xAI's Grok Bot at his household bills: it built a finance app replacing a $15/month budgeting app, generates cycling plans that replaced a $225/yr subscription, and talked to Comcast's support bot after a price hike — $43/month off, $516 a year, as reported.",
    tools="Grok Bot (xAI's agent), Zwift (.zwo workout files), Comcast support chat",
    result="$43/month off the Comcast bill ($516/yr), plus a $15/month app and a $225/yr subscription replaced, as reported by the author",
    difficulty="A weekend", replicability="Medium",
    repl_why="Bill negotiation is a chat any agent can hold; the app and workout replacements depend on how standard your needs are.",
    lede="The money cases in this collection usually start with a spreadsheet. This one starts with a price hike and a support chat — and the detail that makes it believable is who was on the other side: his bot negotiated with Comcast's bot.",
    workflow=[
        "Replace the paid budgeting app first: the bot built a personal finance app covering what the $15/month subscription did.",
        "Replace the training subscription: the bot writes cycling workout plans and uploads them to Zwift as custom .zwo files, retiring a $225/year plan.",
        "When Comcast raised the price, hand the bot the support chat instead of spending your own afternoon in it.",
        "Let bot talk to bot: the agent argued the hike down with the provider's own support bot.",
        "Bank the result and keep the receipts: the author reported the new bill, not a promise.",
    ],
    result_body=[
        "Reported outcome: $43 a month off the Comcast bill — $516 a year — on top of roughly $405 a year in subscriptions the same bot replaced.",
        "All figures are the author's own, from his post; no bill screenshot is in the collection entry, and we file it as reported, not verified. The shape of the case — agent as household negotiator — is the part worth copying.",
    ],
    source_label="Case in the Grok Bot Use Cases directory, from a post by @mikepat711 on X, Dec 14, 2026",
    source_url="https://grokbot-usecases.vercel.app/",
    source_credit="Grok Bot Use Cases",
))

CASES.append(dict(
    slug="grok-tesla-fleet-controller", own=False, cat="devices", tier="reported",
    tool="grok", ttype="automate",
    title="A Tesla owner wired his car to his agent — with an approval gate on the sensitive commands",
    card="Vehicle status, charging and climate control through the Tesla Fleet API, run by a Grok Bot — and the commands that matter ask the owner first.",
    desc="A Tesla owner built a Grok Bot controller for his car over the Fleet API: vehicle status, charging and climate from chat — with an approval step the owner deliberately kept on sensitive commands.",
    tools="Grok Bot (xAI's agent), Tesla Fleet API",
    result="A working car controller with owner approval on sensitive commands, per the collection entry",
    difficulty="A weekend", replicability="Medium",
    repl_why="The Fleet API is public and the pattern is documented; the approval gate is a design choice every copy should keep.",
    lede="The second Tesla in this batch takes the other route to the same idea: instead of an assistant that warms the car on a schedule, this owner built his agent a controller — the car as an API, with the agent holding the remote.",
    workflow=[
        "Connect the car properly: the Tesla Fleet API, the official channel, rather than screen-scraping the app.",
        "Give the agent the read-outs first: vehicle status, battery and charge state on request.",
        "Add the controls people actually want remotely: start/stop charging and climate.",
        "Draw the line in the design: sensitive commands require the owner's approval before the car obeys.",
    ],
    result_body=[
        "Per the collection entry, the controller works as described — status, charging and climate under the agent's hand, approvals intact.",
        "Filed next to the school-run case on purpose: two owners, two philosophies — scheduled routine vs. on-demand control — and the same conclusion. The agent runs the car's chores; the human keeps the keys and the final say.",
    ],
    source_label="Case in the UsecaseBoard Tesla collection (added Oct 14, 2026)",
    source_url="https://usecaseboard.com/tools/tesla",
    source_credit="UsecaseBoard",
))

CASES.append(dict(
    slug="chatgpt-property-tax-appeal", own=False, cat="money", tier="read",
    tool="chatgpt", ttype="life",
    title="Fifteen minutes with ChatGPT cut his property tax bill by $362.50 a year",
    card="Jim Wang fed ChatGPT his Maryland assessment worksheet and the county's own comparable-sales list. It picked the weak points, drafted the appeal — and the county cut his structure value by $25,000.",
    desc="Wallet Hacks' Jim Wang requested his Maryland reassessment worksheet and comparable sales list, fed both to ChatGPT, and filed the appeal it drafted in about 15 minutes. Howard County cut his structure value by $25,000, saving $362.50 a year; a second appeal was pending.",
    tools="ChatGPT (OpenAI), Maryland reassessment worksheet and comparable sales list",
    result="Structure value cut by $25,000; $362.50/year off the tax bill, per the author's own write-up",
    difficulty="One prompt", replicability="High",
    repl_why="The documents are ones any assessed homeowner can request; the workflow is 'your own file + the assessor's own comps → drafted appeal'. Deadlines and rules vary by county.",
    lede="Property tax assessments arrive with an appeal window most people ignore because the paperwork looks like a profession. Jim Wang of Wallet Hacks had won an appeal the manual way in 2023; this time he wanted to see what the chatbot could do with the same file.",
    workflow=[
        "Request the source documents: the state's Residential Worksheet for his reassessment and the comparable sales list the assessment was built on.",
        "Feed both into ChatGPT and ask for the contestable points: recent nearby sales below his assessment, overstated adjustment factors, aggressive line items (a finished basement, a pool).",
        "Take the draft it produces for the written appeal — including a realistic-win estimate (ChatGPT suggested 5–15% at supervisor level) — and pick the number to actually request.",
        "File through the online appeal portal. His account puts the hands-on time at roughly 15 minutes.",
        "Read the county's answer when it comes — and, in his case, file a second appeal on a price-per-square-foot argument when the first win came in modest.",
    ],
    result_body=[
        "The county cut the Structures Market Value by $25,000, worth $362.50 a year at his rates — modest, and the author says so himself; he also notes ChatGPT was 'too flattering' about his chances, which is why this case carries its caveats on its face.",
        "A second appeal was still pending when he last updated the post. Filed as the collection's cleanest money workflow: public documents, a fixed deadline, a drafted argument — and a human who verified before filing.",
    ],
    source_label="Original write-up by Jim Wang on Wallet Hacks, Feb 2026 (updated since)",
    source_url="https://wallethacks.com/how-i-used-chatgpt-to-contest-my-property-taxes/",
    source_credit="Wallet Hacks",
))

CASES.append(dict(
    slug="chatgpt-agent-booked-the-hotel", own=False, cat="life-admin", tier="reported",
    tool="chatgpt", ttype="automate",
    title="The agent picked the same hotel he would have — three times in a row",
    card="A long, fussy instruction block, one booking site, and a hard stop at the payment screen: ChatGPT Agent ran the Gatwick hotel search three times and picked his hotel every time, 5–10 minutes a run.",
    desc="A traveller gave ChatGPT Agent a strict Booking.com brief — the site's own filter names, ranking and tie-break rules, stop at the card screen. Three Gatwick runs each picked the hotel he would have chosen himself, in 5–10 minutes each; Stansted worked, Reykjavík needed a filter dropped.",
    tools="ChatGPT Agent (OpenAI agent mode), Booking.com",
    result="3 of 3 Gatwick runs picked the author's own choice, 5–10 minutes each, per the collection's write-up",
    difficulty="An afternoon", replicability="High",
    repl_why="The transferable asset is the brief: one site, its own filter vocabulary, explicit ranking and tie-breaks, and a payment-screen stop. Agent mode ignores saved project instructions — paste the brief every time.",
    lede="Most 'the agent booked my trip' stories skip the part where the human checks the choice. This one is built around the check: the author ran the same hotel search three times to see whether the agent's pick was luck or judgment.",
    workflow=[
        "Write the brief like a contract: Booking.com only, the site's own filter names, a budget and rating floor, and explicit rules for ranking and breaking ties.",
        "Let the agent work inside his logged-in Booking.com account: search, filter, rank, pick — and stop at the CVC confirmation screen, showing the runner-ups.",
        "Take control for the payment step himself. The agent never holds the card moment.",
        "Repeat the run to test it: three Gatwick runs, then Stansted, then Reykjavík — where it failed until he dropped the air-conditioning filter.",
    ],
    result_body=[
        "Per the write-up: every Gatwick run picked the hotel the author would have chosen himself, in 5–10 minutes; the errors were minor (a wrong star rating shown along the way).",
        "Filed for the boundary as much as the booking: the agent did the searching and the choosing, the human kept the payment and the veto. That is the shape of every travel case in this collection that ends well.",
    ],
    source_label="Case write-up in the Agent Use Cases collection (updated Oct 3, 2026)",
    source_url="https://agentusecases.ai/use-case/book-an-airport-hotel-with-chatgpt-agent",
    source_credit="Agent Use Cases",
))

CASES.append(dict(
    slug="muse-called-tesla-service", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="He never touched the phone. His agent called Tesla service and sent him the transcript",
    card="Phone menus, hold music, multiple humans: Muse made the service call end to end and handed Josh Marino a full transcript of what was said on his behalf.",
    desc="Josh Marino handed a Tesla service call to Meta Muse: the agent navigated the phone menus, waited on hold, spoke with multiple people, and returned a full transcript — the owner never touched the phone.",
    tools="Muse (Meta's personal AI agent, voice calls)",
    result="Service call completed end to end with a full transcript delivered, per the collection entry",
    difficulty="One prompt", replicability="Medium",
    repl_why="The pattern — delegate the call, keep the transcript — transfers to any phone-tree errand; whether the other side stays on the line with an AI varies by company.",
    lede="The third Tesla in this batch isn't about the car at all — it's about the phone call the car generates. Servicing a Tesla means a call: menus, hold time, more than one human. Josh Marino gave the whole chore to his agent.",
    workflow=[
        "Hand over the errand with its goal: call Tesla service, get the service matter handled, report back.",
        "Let the agent work the phone tree — navigating menus and waiting on hold, the two parts of the chore with zero human value.",
        "Let it talk to the humans it reaches, more than one before the matter was done.",
        "Receive the deliverable that makes delegation auditable: a full transcript of the call.",
    ],
    result_body=[
        "Per the collection entry, the call completed without the owner touching the phone, and the transcript is what he got back.",
        "Filed for the transcript. An agent that acts on your behalf in the world owes you a record; 'trust me' is not a deliverable. The phone call is the errand — the transcript is the receipt.",
    ],
    source_label="Case in the UsecaseBoard Tesla collection (added Sep 21, 2026)",
    source_url="https://usecaseboard.com/tools/tesla",
    source_credit="UsecaseBoard",
))

CASES.append(dict(
    slug="muse-recalculated-tote-booking-refund", own=False, cat="business", tier="reported",
    tool="claude", ttype="work",
    title="His agent redid a customer's booking math and started the $167 refund",
    card="A customer cut a tote booking from 50 to 35; the agent recalculated $713 down to $546, started the $167 refund, and emailed the customer the update.",
    desc="Danny J Badalamenti's Muse assistant recalculated a reduced tote booking from $713 to $546, started the $167 refund, and emailed the customer — the money math of running his rental business, handled end to end, as reported.",
    tools="Muse (Meta's personal AI agent)",
    result="$167 refund started on a booking recalculated from $713 to $546, as reported by the collection",
    difficulty="One prompt", replicability="Medium",
    repl_why="Any booking change with arithmetic attached — fewer units, fewer days, a partial refund — is the same shape; the agent needs access to the booking and the customer's contact, and a human should confirm money-out steps.",
    lede="Most money cases in this file are about the owner's own bills. This one is about a customer's money: a booking changed, and somebody had to redo the arithmetic, start the refund, and tell the customer — three small jobs that eat a small operator's afternoon.",
    workflow=[
        "The customer cut her tote booking from 50 totes to 35 — a change that invalidates the original total.",
        "The agent recalculated the booking from $713 down to $546 on the reduced quantity.",
        "It started the $167 refund for the difference.",
        "It emailed the customer the updated figures, so the explanation arrived with the money, not after a chase.",
    ],
    result_body=[
        "As reported by the collection, the refund was $167 — the exact difference between the $713 originally charged and the $546 the smaller booking costs — and the customer was emailed the update by the agent.",
        "Filed for the shape, not the size: refunds and recalculations are where small businesses lose goodwill, because the math is easy and the follow-through is what gets postponed. The agent's value here is that the refund and the email happened together.",
    ],
    source_label="Case in the Use of Muse directory (Business, shared Dec 9, 2026; original post on Threads)",
    source_url="https://www.useofmuse.com/use/muse-recalculated-a-tote-booking-and-started-a-167-refund/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="jeeves-handles-80-of-42000-assistant", own=False, cat="business", tier="reported",
    tool="claude", ttype="work",
    title="Her agent took over 80% of the work she paid a human assistant $42,000 a year to do",
    card="Shannon Kin's Muse assistant Jeeves now handles about 80% of the work she previously paid a human assistant $42,000 a year for — briefings, meeting prep, follow-ups, and monitoring, as reported.",
    desc="Shannon Kin's Muse assistant Jeeves handles roughly 80% of the responsibilities she previously paid a human assistant $42,000 a year to manage — morning briefings, meeting prep, follow-ups, social and flight monitoring — as reported.",
    tools="Muse (Meta's personal AI agent)",
    result="About 80% of a $42,000-a-year human assistant's workload handled by the agent, as reported by the collection",
    difficulty="Standing setup", replicability="Medium",
    repl_why="The recurring shape — briefings, prep, follow-ups, monitoring — is the same for most operators; the agent needs calendar and inbox access, and the collection entry itself notes a human should review drafts and changes before anything is sent or booked.",
    lede="Most assistant cases in this file are about errands. This one is about a payroll line: a human assistant cost $42,000 a year, and the agent now carries most of that job — briefings, prep, follow-ups, and the watching-nothing-happens work in between.",
    workflow=[
        "Jeeves prepares a morning briefing and meeting prep before the day starts.",
        "It handles follow-ups and monitors social accounts and flights in the background.",
        "It made calls to move medical appointments when the schedule changed.",
        "It caught a five-hour error in her American Airlines calendar entries before the error became a missed flight.",
    ],
    result_body=[
        "As reported by the collection, Jeeves now handles approximately 80% of the responsibilities she previously paid a human assistant $42,000 a year to manage.",
        "Filed for the comparison, not a promise: the figure is the previous salary, not a measured saving — the owner still reviews its work, and the entry notes agents in similar setups make mistakes. What is checkable is the shape: a standing, scheduled assistant job, not a one-off prompt.",
    ],
    source_label="Case in the Use of Muse directory (Business, shared Nov 4, 2026 by Shannon Kin)",
    source_url="https://useofmuse.com/use/jeeves-handles-80-of-the-work-she-paid-a-human-assistant-42-000-a-year-to-do/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-flagged-25000-trip-email", own=False, cat="business", tier="reported",
    tool="claude", ttype="work",
    title="Her agent found the $25,000 booking email that sat unread for a month",
    card="Tyesha, a travel agency owner, missed an Outlook email about a 15-person family trip to Nickelodeon Punta Cana with a $25,000 budget for almost a month; her agent surfaced it, helped her reply, and the family booked, as reported.",
    desc="Tyesha Renee's Muse agent surfaced an Outlook email about a 15-person family trip with a $25,000 budget, unread for almost a month; it helped her reply and the family booked.",
    tools="Muse (Meta's personal AI agent)",
    result="A $25,000-budget, 15-person family-trip booking rescued from an email unread for almost a month, as reported by the collection",
    difficulty="One prompt", replicability="Medium",
    repl_why="Any inbox where client enquiries can age unanswered has the same shape; the agent needs read access to the inbox, and the owner reviews the draft reply before anything is sent.",
    lede="The most expensive email in a small agency is not the angry one — it is the booking enquiry nobody opened. This one sat unread in Outlook for almost a month: 15 people, one family trip, a $25,000 budget.",
    workflow=[
        "The enquiry email about the 15-person family trip to Nickelodeon Punta Cana sat unread in Outlook for almost a month.",
        "Asked to sweep the inbox, the agent surfaced that email and brought it to the owner's attention.",
        "It helped her work out how to respond to a client who had waited nearly a month.",
        "She reviewed and sent the reply — and the family booked.",
    ],
    result_body=[
        "As reported by the collection, the trip carried a $25,000 budget and the family booked after the reply went out — revenue that was one ignored inbox away from going to another agency.",
        "Filed for the shape: the agent did not sell anything. It found the money that was already in the building, in the one place a busy owner stops looking — last month's unread mail. The $25,000 is the trip's budget, not the agency's commission; the checkable point is that the booking happened at all.",
    ],
    source_label="Case in the Use of Muse directory (Business, shared Nov 20, 2026 by Tyesha Renee; original post on Facebook)",
    source_url="https://www.useofmuse.com/use/muse-flagged-a-25-000-family-trip-email-that-sat-unread-for-a-month/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-recovered-517-cancelled-subscription", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent recovered $517.82 from a subscription he had already cancelled",
    card="Donnie Small cancelled his Albert Genius subscription in writing on March 22, 2025, but was charged $39.99 a month anyway — $517.82 in total; his agent spotted the charges, helped file a CFPB complaint, and tracked every refund until the full amount was back, as reported.",
    desc="Donnie Small's Muse agent recovered $517.82 charged after he cancelled Albert Genius in writing; it spotted the charges, helped file a CFPB complaint, and tracked the refunds.",
    tools="Muse (Meta's personal AI agent)",
    result="$517.82 recovered in full after a cancelled subscription kept charging $39.99 a month, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Any bank feed can hide post-cancellation charges; the agent needs bank-feed access and the cancellation record, and the owner reviews the complaint before it is filed.",
    lede="Cancelling in writing is supposed to end the charges. Donnie Small cancelled Albert Genius on March 22, 2025 — and $39.99 kept leaving his account every month, $517.82 in total, until his agent went looking for exactly that pattern.",
    workflow=[
        "The owner had cancelled the subscription in writing on March 22, 2025; the $39.99 monthly charges continued anyway.",
        "Asked to check the bank feed for charges from already-cancelled subscriptions, the agent spotted the Albert Genius charges and totalled them at $517.82.",
        "It helped him file a CFPB complaint — reviewed by the owner before filing.",
        "It tracked every refund as it posted, until the full $517.82 was back.",
    ],
    result_body=[
        "As reported by the collection, the full $517.82 was recovered — not a partial credit, and the figure is the total of the post-cancellation charges themselves, so it is checkable against the bank feed line by line.",
        "Filed for the shape: post-cancellation charging is invisible until someone audits for it specifically. A standing bank-feed check for dead subscriptions is a one-prompt audit most households have never run.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Nov 15, 2026 by Donnie Small)",
    source_url="https://www.useofmuse.com/use/muse-helped-recover-517-82-from-a-cancelled-subscription/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-compared-car-insurance-saved-1530", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent compared car insurance at five insurers and saved $1,530 a year",
    card="The MBI Deep Dives author gave his agent his car insurance details; it filled in the forms at five insurers and showed the quotes, saving $1,530 a year by switching carriers with the same coverage, as reported.",
    desc="An agent filled in car insurance forms at five insurers and found the same coverage for $1,530 less a year; it now repeats the search every five months, ahead of each renewal.",
    tools="Muse (Meta's personal AI agent)",
    result="$1,530 a year saved by switching carriers with the same coverage, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with a current policy can hand over its details; the agent needs the policy and vehicle details, and the owner reviews the quotes and coverage before any switch.",
    lede="Car insurance renews on autopilot, and the price creeps with it. The MBI Deep Dives author handed his policy details to his agent instead — and got five competing quotes for the same coverage, the cheapest $1,530 a year less.",
    workflow=[
        "The owner gave the agent his current car insurance details.",
        "The agent filled in the forms at five insurers and collected quotes for the same coverage.",
        "It showed the quotes side by side; switching carriers saved $1,530 a year with the coverage unchanged.",
        "The agent now repeats the search every five months, ahead of each renewal.",
    ],
    result_body=[
        "As reported by the collection, the saving is $1,530 a year — an annual figure on a recurring bill, not a one-off refund, and it rests on the coverage staying the same, which the owner reviewed before switching.",
        "Filed for the shape: the five-month repeat is the point. A one-time comparison decays at the next renewal; a scheduled re-check turns the saving into a standing habit the owner never has to remember.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Nov 13, 2026 by MBI Deep Dives)",
    source_url="https://www.useofmuse.com/use/car-insurance-compared-at-five-insurers-saving-1-530-a-year/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-switched-auto-insurance-saved-3500", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent switched his auto insurance and saved $3,500 a year",
    card="Joseph Devoy uploaded his car insurance policy; his agent found identical coverage about $3,500 a year cheaper, bought the new policy and cancelled the old one in about five minutes, as reported.",
    desc="An agent reviewed an uploaded car insurance policy, found identical coverage about $3,500 a year cheaper, and completed the switch — new policy bought, old one cancelled — in about five minutes.",
    tools="Muse (Meta's personal AI agent)",
    result="$3,500 a year saved on identical coverage, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can upload a current policy; the agent needs that document, and the owner should review and approve the new policy before anything is bought or cancelled.",
    lede="Most insurance switches die in the comparison tabs. Joseph Devoy uploaded his policy instead — his agent found the same coverage about $3,500 a year cheaper and finished the switch, new policy bought and old one cancelled, in about five minutes.",
    workflow=[
        "The owner uploaded his current car insurance policy.",
        "The agent found identical coverage about $3,500 a year cheaper; neither insurer is named in the source entry.",
        "The owner reviewed and approved the new policy before purchase — the checkpoint the source page itself names.",
        "The agent bought the new policy and cancelled the old one, completing the switch in about five minutes.",
    ],
    result_body=[
        "As reported by the collection, the saving is about $3,500 a year on identical coverage — the largest single insurance figure in this directory so far, and an annual saving on a recurring bill rather than a one-off refund.",
        "Filed for the shape: this switch went all the way through — bought and cancelled, not just quoted. That is also why the approval checkpoint matters: an agent that can complete a purchase needs the owner's sign-off before it does.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 10, 2026 by Joseph Devoy)",
    source_url="https://www.useofmuse.com/use/switched-auto-insurance-saving-3-500-a-year/",
    source_credit="Use of Muse",
))


CASES.append(dict(
    slug="muse-found-forgotten-subscriptions-100-month", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent found forgotten subscriptions worth about $100 a month",
    card="Scott Burka's agent found forgotten subscriptions — including ones his kids had signed up for on their iPads and a chess account — and helped him cancel about $100 a month in expenses that had been completely under the radar, as reported.",
    desc="An agent audited Scott Burka's payment records, found forgotten subscriptions including his kids' iPad sign-ups and a chess account, and helped cancel about $100 a month — about $1,200 a year.",
    tools="Muse (Meta's personal AI agent)",
    result="About $100 a month (about $1,200 a year) in forgotten subscriptions found and cancelled, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with payment records can run the same audit; the agent needs access to those records, and the owner confirms each subscription before anything is cancelled.",
    lede="The subscriptions nobody remembers signing up for are the ones that never get cancelled. Scott Burka's agent went through his payment records and found about $100 a month of them — including sign-ups his kids had made on their iPads and a chess account — all completely under the radar.",
    workflow=[
        "The owner made his payment and subscription records accessible to the agent.",
        "Asked to find forgotten subscriptions — including ones family members may have signed up for — the agent surfaced the list, including iPad sign-ups by his kids and a chess account.",
        "The owner reviewed the list and confirmed which subscriptions to cancel.",
        "The agent helped cancel them, saving about $100 a month.",
    ],
    result_body=[
        "As reported by the collection, the saving is about $100 a month — about $1,200 a year — and the source entry does not name every subscription, so this file does not invent a list beyond the iPad sign-ups and chess account it does name.",
        "Filed for the shape: forgotten subscriptions are a family problem, not just a personal one — the charges hide across other people's devices. A periodic audit that includes family sign-ups catches a class of spending a solo review misses.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Nov 10, 2026 by Scott Burka)",
    source_url="https://www.useofmuse.com/use/muse-found-forgotten-subscriptions-worth-about-100-a-month/",
    source_credit="Use of Muse",
))


CASES.append(dict(
    slug="muse-claimed-800-unclaimed-property", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent found over $800 in unclaimed property across the states he had lived in",
    card="His agent searched every state he had lived in for unclaimed property in his name and filled out the claim forms in about ten minutes, finding over $800 — the source does not say whether the claims were paid out, as reported.",
    desc="An agent searched the unclaimed-property records of every state the owner had lived in, found over $800 in his name, and filled out the claim forms in about ten minutes; payout is not confirmed in the source.",
    tools="Muse (Meta's personal AI agent)",
    result="Over $800 in unclaimed property found and claim forms filled out, as reported by the collection (payout not confirmed)",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can list the states they have lived in; the agent needs that list and the owner's personal details for the claims, and the owner reviews each form before it is submitted.",
    lede="Unclaimed property sits in state databases under names nobody checks. His agent searched every state he had lived in, found over $800 in his name, and filled out the claim forms in about ten minutes.",
    workflow=[
        "The owner gave the agent the list of states he had lived in and the personal details the claims need.",
        "The agent searched each state's unclaimed-property records for his name.",
        "The owner reviewed the property found and the claim forms the agent prepared — the checkpoint the source page itself names.",
        "The agent filled out the claim forms, covering over $800 in found property, in about ten minutes.",
    ],
    result_body=[
        "As reported by the collection, the figure is over $800 found, with the claim forms filled out. The source entry does not say whether the claims were paid out, so this file counts the outcome as claims filed, not money received — finding property is not a guarantee of payout.",
        "Filed for the shape: the search only works because it is exhaustive. Checking one current state misses every earlier address; an agent that works through the full list of states lived in turns a chore nobody finishes into a ten-minute sweep.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 10, 2026 by @WaitWhat)",
    source_url="https://www.useofmuse.com/use/claimed-800-in-unclaimed-property-across-states/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-filed-five-vet-bills-1504", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent filed five forgotten vet bills worth $1,504.72 with pet insurance",
    card="Paul Wright asked his agent to catch him up on his unfiled vet bills — it filed all five, totaling $1,504.72, with pet insurance after a webpage login and a cookie click; the source does not say whether the claims were paid, as reported.",
    desc="An agent filed Paul Wright's five forgotten vet bills, totaling $1,504.72, with his pet insurance after a webpage login and cookie click; reimbursement is not confirmed in the source.",
    tools="Muse (Meta's personal AI agent)",
    result="$1,504.72 in vet bills filed with pet insurance across five claims, as reported by the collection (payout not confirmed)",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with unfiled vet bills and a pet insurance login can run the same catch-up; the owner supplies the bills and reviews each claim before it is filed.",
    lede="Unfiled vet bills are money already spent, waiting on paperwork nobody gets around to. Paul Wright asked his agent to catch him up — and it filed all five forgotten bills, totaling $1,504.72, with his pet insurance.",
    workflow=[
        "The owner gathered his unfiled vet bills and had his pet insurance login ready.",
        "Asked to catch him up on the unfiled bills, the agent prepared the claims from the bills he supplied.",
        "The owner reviewed each claim before it was submitted — the checkpoint the source page itself names.",
        "After a webpage login and a cookie click, the agent filed all five bills, totaling $1,504.72, with the pet insurer.",
    ],
    result_body=[
        "As reported by the collection, five bills totaling $1,504.72 were filed. The source entry does not say whether the claims were paid, so this file counts the outcome as claims filed, not reimbursement received — filing is not a guarantee of payout.",
        "Filed for the shape: the backlog, not the filing, is the hard part. Each bill alone is too small to prioritise and too fiddly to ignore, so the pile grows; an agent that clears the whole backlog in one pass turns five open loops into five submitted claims.",
    ],
    source_label="Case in the Use of Muse directory (Productivity, shared Sep 9, 2026 by Paul Wright, @2wrightfeet)",
    source_url="https://www.useofmuse.com/use/filed-five-forgotten-vet-bills-worth-1-504-72/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-caught-hoa-double-charge-1900", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent caught his HOA double-charging him and a $1,900 refund was requested",
    card="While updating Brian Marcelo's budget expenses, his agent spotted that his homeowners association was double-charging him — he emailed them to request a $1,900 refund; the source does not say whether the refund was paid, as reported.",
    desc="An agent updating Brian Marcelo's budget expenses spotted his homeowners association double-charging him; he emailed them to request a $1,900 refund, which the source does not confirm was received.",
    tools="Muse (Meta's personal AI agent)",
    result="$1,900 refund requested from the HOA after a double charge was caught, as reported by the collection (refund not confirmed as received)",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone who pays recurring HOA or utility charges can run the same duplicate check over their budget and payment records; the owner reviews the refund request before it is sent.",
    lede="A double charge hides in plain sight when the bill is routine. While updating Brian Marcelo's budget expenses, his agent spotted that his homeowners association was charging him twice — and he emailed them to request a $1,900 refund.",
    workflow=[
        "The owner had his budget expenses and payment records accessible to the agent.",
        "While updating the budget expenses, the agent checked for duplicate or double charges and found the HOA charging twice.",
        "The owner reviewed the double charge and the refund request before sending — the checkpoint the source page itself names.",
        "He emailed the homeowners association to request the $1,900 refund.",
    ],
    result_body=[
        "As reported by the collection, the outcome is a $1,900 refund requested, not received: the source entry is explicit that the refund depends on the HOA's response, so this file counts the outcome as a claim made, not money back.",
        "Filed for the shape: duplicate charges survive because each individual bill looks plausible. The catch only happens when someone lines the charges up against each other — exactly the kind of line-by-line comparison an agent does without getting bored, and a homeowner almost never does.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 13, 2026 by Brian Marcelo, @brianmarcelo)",
    source_url="https://www.useofmuse.com/use/caught-the-hoa-double-charging-claimed-a-1-900-refund/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-saved-20-xfinity-apple-watch", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent cut his Xfinity bill by $20 a month and a free Apple Watch followed",
    card="Nam Nguyen asked his agent to check his Xfinity account — it saved him $20 a month on its own; with one extra hint he supplied by phone, Xfinity threw in a free Apple Watch, as reported.",
    desc="An agent checked Nam Nguyen's Xfinity account and found a plan change saving $20 a month ($240 a year); a hint he supplied by phone also brought a free Apple Watch from Xfinity.",
    tools="Muse (Meta's personal AI agent), Xfinity account access",
    result="$20 a month ($240 a year) saved on his Xfinity plan, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with an ISP account can ask for the same check; the agent needs account access, and the owner approves any plan change before it is accepted.",
    lede="Cable bills creep because nobody re-checks the plan they already have. Nam Nguyen asked his agent to check his Xfinity account — and it saved him $20 a month on its own, before he added one hint of his own by phone that brought a free Apple Watch with it.",
    workflow=[
        "The owner had his Xfinity account access ready and asked the agent to check the account for savings.",
        "The agent reviewed the plan and found a change worth $20 a month.",
        "The owner reviewed the recommended change and the monthly saving before approving it — the checkpoint the source page itself names.",
        "The agent completed the approved change; the Apple Watch came from an extra hint the owner supplied by phone, not from the agent alone, and this file keeps that attribution.",
    ],
    result_body=[
        "As reported by the collection, the saving is $20 a month — $240 a year — on a recurring bill, which makes it worth more than a one-off refund of the same headline size.",
        "Filed for the shape: the saving was sitting inside an account the owner already had. No switching, no new provider — just an agent doing the plan re-check that subscribers almost never do themselves.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 19, 2026 by Nam Nguyen, @nam.n.nguyen)",
    source_url="https://www.useofmuse.com/use/saved-20-mo-on-xfinity-got-a-free-apple-watch/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-chased-114-google-cloud-refund", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent chased a $114.14 Google Cloud refund for an idle database to done",
    card="Sid Saladi spotted an idle Google Cloud database billing $9.54 a month in Gmail receipts — his agent drafted the refund request, argued the follow-up, and Google waived $114.14 thirty-nine minutes later, as reported.",
    desc="An agent found an idle Google Cloud database billing $9.54 a month in Sid Saladi's Gmail receipts, drafted the refund request and argued the follow-up; Google waived $114.14 thirty-nine minutes later.",
    tools="Muse (Meta's personal AI agent), Gmail",
    result="$114.14 waived by Google after a refund request for idle database billing, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with cloud billing receipts in email can run the same sweep; the agent needs Gmail access, and the owner reviews the refund draft before it is sent.",
    lede="An idle database billing $9.54 a month is too small to fight about and too steady to ignore — it had quietly added up to $114.14. Sid Saladi spotted it in his Gmail receipts; his agent drafted the refund request, argued the follow-up, and Google waived the full $114.14 thirty-nine minutes later.",
    workflow=[
        "The owner spotted the idle Google Cloud database billing $9.54 a month in his Gmail receipts.",
        "Asked to chase it, the agent drafted the refund request for the unused database billing.",
        "The owner reviewed the drafted request before it was sent — the checkpoint the source page itself names.",
        "The agent argued the follow-up, and Google waived $114.14 thirty-nine minutes later.",
    ],
    result_body=[
        "As reported by the collection, the $114.14 was waived — a completed outcome, not just a request filed. The source page is equally clear that refund approval depends on Google, not on the agent, so the same request is not guaranteed the same answer.",
        "Filed for the shape: small recurring cloud charges survive because each month's amount is below the annoyance threshold. The receipts already contain the evidence; an agent that reads them turns a year of quiet billing into one refund conversation.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 20, 2026 by Sid Saladi)",
    source_url="https://www.useofmuse.com/use/chased-a-114-14-google-cloud-refund-to-done/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-found-325-flight-after-sold-out", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="His agent found a $325.40 flight home after two cheaper seats sold out",
    card="An FAA ground stop stranded Rachel Gainsbrugh in Florida on her son's homecoming night — her agent Pip found a $419 seat that sold out, then a $425 seat that sold out, then a $325.40 seat and booked it, as reported.",
    desc="After an FAA ground stop stranded Rachel Gainsbrugh in Florida, her agent searched through two seats that sold out ($419 and $425) and booked a $325.40 seat home the same night.",
    tools="Muse (Meta's personal AI agent)",
    result="$325.40 flight booked home after two earlier seats ($419 and $425) sold out during the search, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone disrupted mid-trip can run the same search; the agent needs the route and date, and the owner approves the fare before it books.",
    lede="A ground stop, a stranded traveller, and a homecoming the same night. Rachel Gainsbrugh's agent Pip worked through the disruption: a $419 seat sold out, a $425 seat sold out, and then a $325.40 seat — cheaper than both — was found and booked.",
    workflow=[
        "The owner was stranded in Florida by an FAA ground stop, with her son's homecoming that night.",
        "Her agent searched for a flight home and found a $419 seat, which sold out before booking.",
        "A second seat at $425 also sold out; the agent kept searching instead of stopping at the first failure.",
        "The owner reviewed the fare before booking — the checkpoint the source page itself names — and the agent booked the $325.40 seat.",
    ],
    result_body=[
        "As reported by the collection, the $325.40 seat was booked — a completed booking, and notably cheaper than the two seats that sold out first ($419 and $425). The source does not name the airline or route, so this file does not either.",
        "Filed for the shape: disruption searches are a race against other stranded passengers buying the same seats. An agent that keeps searching after two sell-outs, instead of reporting failure, is the difference between getting home and not.",
    ],
    source_label="Case in the Use of Muse directory (Travel, shared Nov 14, 2026 by Rachel Gainsbrugh, @short.term.gems)",
    source_url="https://www.useofmuse.com/use/muse-found-a-325-40-flight-home-after-two-seats-sold-out/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-belkin-warranty-replacement-6-days", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="His agent filed his Belkin warranty claim in English; the replacement arrived in 6 days",
    card="Akiyan delegated a Belkin warranty claim in English to his agent — filed Nov 8, replacement arrived Nov 14, six days later against a 16-day estimate; his only step was sending a photo of the envelope to confirm, as reported.",
    desc="An agent filed Akiyan's Belkin warranty claim in English on Nov 8; the replacement arrived Nov 14, six days later, against a 16-day estimate, with the owner only sending a confirmation photo.",
    tools="Muse (Meta's personal AI agent)",
    result="Replacement arrived 6 days after filing (filed Nov 8, arrived Nov 14), against a 16-day estimate, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with a product under warranty can delegate the same claim; the agent needs the product and purchase details, and the owner reviews the claim before it is filed.",
    lede="Warranty claims stall on language and paperwork. Akiyan handed his Belkin claim to his agent to file in English: filed on November 8, and the replacement arrived on November 14 — six days later, against a 16-day estimate. His only step in the whole process was sending a photo of the envelope to confirm.",
    workflow=[
        "The owner had the Belkin product and purchase details ready and delegated the claim.",
        "The agent prepared the warranty claim in English from those details.",
        "The owner reviewed the claim details before it was filed — the checkpoint the source page itself names.",
        "The agent filed the claim; the owner sent a photo of the envelope to confirm, and the replacement arrived six days after filing.",
    ],
    result_body=[
        "As reported by the collection, the replacement arrived on November 14, six days after the November 8 filing, against a 16-day estimate the source page records. Replacement timing still depends on the warranty provider, not the agent — the source is explicit about that limit too.",
        "Filed for the shape: a warranty claim is a bounded, document-driven errand with a clear done state. Delegating it removes the language and form-filling friction that makes owners postpone claims until the warranty lapses.",
    ],
    source_label="Case in the Use of Muse directory (Productivity, shared Nov 15, 2026 by Akiyan, @akiyan7star)",
    source_url="https://www.useofmuse.com/use/delegated-a-belkin-warranty-claim-to-muse-replacement-arrived-in-6-days/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-found-unused-subscription-4300-yen", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent found an unused subscription charging ¥4,300 a month since January",
    card="While helping someone onboard, the agent found an unused subscription charging ¥4,300 a month since January and cancelled it almost fully automatically, as reported.",
    desc="During onboarding, an agent found an unused subscription charging ¥4,300 a month since January and cancelled it almost fully automatically; the source does not name the service or a total paid.",
    tools="Muse (Meta's personal AI agent), subscription / payment records",
    result="Unused subscription charging ¥4,300 a month since January found and cancelled, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can ask for the same sweep of their subscriptions and payment records; the agent needs access to those records, and the owner confirms which subscription to cancel before it is cancelled.",
    lede="The charge had been running since January: ¥4,300 a month for a subscription nobody was using. It surfaced not in a dedicated audit but during onboarding, when the agent reviewed the person's subscriptions and payment records — and then cancelled it almost fully automatically.",
    workflow=[
        "The owner made their subscription and payment records accessible to the agent during onboarding.",
        "The agent reviewed them for subscriptions being paid for but not used.",
        "The owner confirmed the unused subscription, including the ¥4,300 monthly charge, before cancellation — the checkpoint the source page itself names.",
        "The agent cancelled it almost fully automatically.",
    ],
    result_body=[
        "As reported by the collection, the ¥4,300 monthly charge was cancelled. The source does not name the service or state a total amount paid, so this file does not invent one: at ¥4,300 a month since January, the avoidable future charge is the verified figure.",
        "Filed for the shape: unused subscriptions survive because each month's charge is small enough to ignore and steady enough to forget. A sweep at onboarding — the moment records are already open — catches them before another year runs.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Nov 20, 2026 by Sazanami Works, @sazanami_works185)",
    source_url="https://www.useofmuse.com/use/muse-found-an-unused-subscription-charging-4-300-a-month-since-january/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-completed-90-data-broker-opt-outs", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="His agent worked through 90 data-broker opt-outs for him",
    card="Andru Edwards reports his agent — running in its own isolated computer with one-time virtual cards — already worked through 90 data-broker opt-outs for him, alongside bookings, purchases and paperwork, as reported.",
    desc="Andru Edwards' agent, running in its own isolated computer with one-time virtual cards for purchases, worked through 90 data-broker opt-outs and also handles his bookings, purchases, spending tracking and paperwork.",
    tools="Muse (Meta's personal AI agent), browser agent, one-time virtual cards",
    result="90 data-broker opt-outs worked through, as reported by the collection",
    difficulty="Standing setup", replicability="Medium",
    repl_why="Anyone can hand over the same batch; the agent needs the personal details the opt-out forms require, and the owner reviews opt-out submissions and approves any purchase before it is made.",
    lede="Data-broker opt-outs are the purest form of delegable drudgery: dozens of near-identical forms, each asking for the same personal details, none worth an afternoon of a human's time. Andru Edwards set his agent up in its own isolated computer, with one-time virtual cards for purchases — and reports it already worked through 90 of them.",
    workflow=[
        "The owner set the agent up in its own isolated computer, with one-time virtual cards for purchases, and had the personal details the opt-out forms require ready.",
        "The agent worked through the data-broker opt-outs as a batch, alongside bookings, purchases, spending tracking and paperwork.",
        "The owner reviews opt-out submissions before they are filed and approves any purchase before the agent buys — the checkpoints the source page itself names.",
        "In the comments, the owner reported the count: 90 data-broker opt-outs already worked through, within a few days of starting.",
    ],
    result_body=[
        "As reported by the collection, the figure is 90 opt-outs — a count the owner himself gave in the comments, not a marketing total. The source does not list which brokers, so this file does not either.",
        "Filed for the shape: privacy cleanup fails on volume, not difficulty. Ninety identical small tasks are exactly what a person postpones forever and an agent finishes as a batch — with the isolation and one-time cards keeping the risk surface small while it works with personal details.",
    ],
    source_label="Case in the Use of Muse directory (Productivity, shared Sep 18, 2026 by Andru Edwards, @andru)",
    source_url="https://www.useofmuse.com/use/muse-completed-90-data-broker-opt-outs/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-built-holiday-gift-tracker-500", own=False, cat="build", tier="reported",
    tool="claude", ttype="build",
    title="His agent built a holiday gift tracker on a $500 budget, prices checked hourly",
    card="Muse built Surya Kunju a holiday gift tracker: a $500 budget split four ways, with gift prices checked every hour, as reported.",
    desc="Surya Kunju's agent built a holiday gift tracker that splits a $500 budget four ways and checks gift prices every hour; the source does not list the gifts or the stores.",
    tools="Muse (Meta's personal AI agent), browser agent, scheduled price checks",
    result="Holiday gift tracker built: $500 budget split four ways, gift prices checked every hour, as reported by the collection",
    difficulty="An afternoon", replicability="High",
    repl_why="Anyone can hand over the same job; the agent needs the gift list and the stores or pages to check, and the owner reviews the list and budget split before tracking starts.",
    lede="Holiday gift buying fails in two places: the budget drifts, and prices move after you stop watching. Surya Kunju's agent built the tracker that watches both — a $500 budget split four ways, with every gift's price re-checked every hour through the season.",
    workflow=[
        "The owner prepared the gift list and the $500 budget, split four ways.",
        "The agent built a tracker holding the gifts against that split.",
        "The owner reviewed the tracker, the gifts and the budget split for accuracy — the checkpoint the source page itself names.",
        "Once set up, price checks run on a schedule: every hour, so the current price is always what the tracker shows.",
    ],
    result_body=[
        "As reported by the collection, the tracker exists and runs: $500 split four ways, prices checked hourly. The source does not list the gifts or the stores, so this file does not either.",
        "Filed for the shape: the value is not the spreadsheet, it is the standing watch. A price checked once is a snapshot; a price checked hourly through the buying season is a buying signal — the same scheduled-check pattern this fleet uses for its own price and index monitoring.",
    ],
    source_label="Case in the Use of Muse directory (Shopping, shared Nov 15, 2026 by Surya Kunju, @ai_suryakunju)",
    source_url="https://www.useofmuse.com/use/muse-built-a-holiday-gift-tracker-with-prices-checked-every-hour/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-negotiated-internet-bill-down-50-percent", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent negotiated his internet bill down 50% for two years",
    card="Adam Singer had Muse negotiate with his internet provider and got his bill cut in half for two years, as reported.",
    desc="Adam Singer's agent negotiated with his internet provider and cut his bill by 50% for two years; the source does not name the provider or the dollar amount.",
    tools="Muse (Meta's personal AI agent), internet provider account",
    result="Internet bill cut by 50% for two years, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can ask for the same negotiation; the agent needs the provider and account details, and the owner approves any new rate or term before it is accepted.",
    lede="Internet bills rise by default and fall only when somebody argues. Adam Singer handed the argument to his agent — and reports the outcome in the two numbers that matter: the bill was cut in half, and the lower rate holds for two years.",
    workflow=[
        "The owner provided the internet provider and account details.",
        "The agent negotiated a lower bill with the provider on the owner's behalf.",
        "The owner reviewed the negotiated rate and term before anything was accepted — the checkpoint the source page itself names.",
        "The result: the bill cut by 50%, locked for two years.",
    ],
    result_body=[
        "As reported by the collection, the cut is 50% for two years. The source does not name the provider or state a dollar amount, so this file claims neither — a percentage and a term are the verified figures, and they are enough to judge the case.",
        "Filed for the shape: a bill negotiation is a bounded, repeatable errand with a clear done state, and the discount compounds quietly — half price, every month, for twenty-four months, from one conversation the owner did not have to sit through.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 14, 2026 by Adam Singer, @_adamsinger)",
    source_url="https://www.useofmuse.com/use/negotiated-internet-bill-down-50-for-two-years/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-email-receipt-audit-100-month", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent scanned six months of email receipts and found a forgotten $100-a-month subscription",
    card="A scan of six months of email receipts found a forgotten $100-a-month Claude Max subscription on a corporate card — about $1,200 a year, as reported; the source does not say whether it was cancelled.",
    desc="An agent scanned six months of email receipts and found a forgotten $100-a-month Claude Max subscription on a corporate card, about $1,200 a year; the source does not say whether the subscription was cancelled.",
    tools="Muse (Meta's personal AI agent), Gmail email receipts",
    result="Forgotten $100-a-month Claude Max subscription found in six months of email receipts, about $1,200 a year, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can ask for the same receipt sweep; the agent needs access to the email receipts, and the owner confirms the subscription before anything is cancelled.",
    lede="The receipts were already in the inbox — six months of them, including a $100-a-month Claude Max charge on a corporate card for a subscription nobody remembered. It took an agent reading receipts as a batch, not a human remembering a signup, to surface it.",
    workflow=[
        "The owner made six months of email receipts accessible to the agent.",
        "The agent scanned them for recurring subscriptions the owner had forgotten about.",
        "The owner reviewed the subscription the agent found, including the $100 monthly charge — the checkpoint the source page itself names.",
        "Cancelling it would save about $1,200 a year; the source page states plainly that it does not say whether the subscription was cancelled.",
    ],
    result_body=[
        "As reported by the collection, the verified figures are the run rate and the window: $100 a month, found in six months of email receipts, on a corporate card — about $1,200 a year. This file does not claim a confirmed cancellation, because the source does not either.",
        "Filed for the shape: email receipts are a ledger nobody reads. A scheduled sweep of that ledger catches the forgotten subscription class that a bank-statement glance misses, because the receipt names what the charge was for.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 9, 2026 by @idobn)",
    source_url="https://www.useofmuse.com/use/email-receipt-audit-found-a-forgotten-100-mo-subscription/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-watches-booked-travel-price-drops-600", own=False, cat="money", tier="reported",
    tool="claude", ttype="automate",
    title="His agent watches his booked flights and hotels for price drops",
    card="Adam Bader has Muse watch prices on his already-booked flights and hotels and contact the provider for the lower rate when they drop — one commenter reported it saved them $600, as reported.",
    desc="Adam Bader's agent watches prices on already-booked flights and hotels and contacts the provider for the lower rate when prices drop; a commenter on the source post reported saving $600, and no saving is claimed for Adam himself.",
    tools="Muse (Meta's personal AI agent), browser agent, booked flight and hotel details",
    result="Standing price-drop watch on booked flights and hotels; $600 saving reported by a commenter on the source post, as reported by the collection",
    difficulty="Standing setup", replicability="High",
    repl_why="Anyone can set up the same watch; the agent needs the booking details, and the owner approves any rebooking or rate change before the provider is contacted.",
    lede="A booking is usually the end of price shopping — which is exactly when prices keep moving. Adam Bader's agent keeps watching after the booking: flights and hotels already paid for, checked for drops, with the provider contacted for the lower rate when one appears.",
    workflow=[
        "The owner provided the booked flight and hotel details.",
        "The agent watches those bookings' prices as a scheduled background check.",
        "The owner reviews any lower rate the agent finds before it acts — the checkpoint the source page itself names.",
        "When a price drops, the agent contacts the provider for the lower rate; whether a lower rate is granted depends on the provider's policy, as the source notes.",
    ],
    result_body=[
        "As reported by the collection, the $600 figure belongs to a commenter on the source post, not to Adam himself — the source states plainly that it does not give Adam's own saving, so this file claims none for him. The verified case is the standing watch itself.",
        "Filed for the shape: this is the same scheduled-check pattern as the gift tracker in this collection, pointed at travel. The value is not a one-time search, it is that the check keeps running after the human has stopped looking.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 13, 2026 by Adam Bader, @adambader)",
    source_url="https://www.useofmuse.com/use/auto-monitors-booked-flights-and-hotels-for-price-drops/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-turned-support-ticket-100-discount", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent filed a support ticket and turned it into a $100 device discount",
    card="Dare Obasanjo had Muse file an out-of-warranty support ticket over poor battery life and got a $100 discount on a device, as reported; the source does not name the device.",
    desc="Dare Obasanjo had Muse file an out-of-warranty support ticket over poor battery life and got a $100 discount on a device; the source does not name the device, and his stated plan is to make the $20-a-month subscription pay for itself in found savings.",
    tools="Muse (Meta's personal AI agent), browser agent, device support",
    result="$100 device discount from an out-of-warranty support ticket over poor battery life, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can ask for the same ticket; the agent needs the device and issue details, and the owner reviews the ticket before it is filed — any discount depends on the manufacturer's response.",
    lede="An out-of-warranty device with poor battery life usually ends in a shrug or a full-price replacement. Dare Obasanjo handed the support ticket to his agent instead — and reports a $100 discount as the outcome, against a $20-a-month subscription he wants the agent to pay for in found savings.",
    workflow=[
        "The owner provided the device details and the battery issue.",
        "The agent prepared an out-of-warranty support ticket about the poor battery life.",
        "The owner reviewed the ticket before the agent filed it — the checkpoint the source page itself names.",
        "The result: a $100 discount on a device; the source does not name the device.",
    ],
    result_body=[
        "As reported by the collection, the verified figure is the $100 discount. The source does not name the device or the manufacturer, so this file claims neither — a ticket filed and a discount granted are the checkable facts.",
        "Filed for the shape: a support ticket is a bounded errand with a clear done state, and an out-of-warranty ask costs nothing to make. The discount depended on the manufacturer's response, which the source states outright — the workflow creates the chance, it does not guarantee it.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 14, 2026 by Dare Obasanjo, @carnage4life)",
    source_url="https://www.useofmuse.com/use/turned-the-muse-subscription-into-a-100-device-discount/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-nova-paid-bills-35-682", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent Nova pays his bills from a photo — a $35 ticket and a $682 invoice",
    card="Marshall Haas has his agent Nova pay bills from a photo: a $35 overdue parking ticket and a $682 lawyer invoice, each approved by him before payment, as reported.",
    desc="Marshall Haas has his agent Nova handle bills from a photo: a $35 overdue parking ticket paid from a snapped photo and a $682 lawyer invoice approved for payment, after ten years of texting bill photos to a human assistant.",
    tools="Muse (Meta's personal AI agent), bill photos, payment method on file",
    result="Two bills paid from photos: a $35 overdue parking ticket and a $682 lawyer invoice, $717 in total, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone can hand over the same errand; the agent needs a photo of the bill and a payment method on file, and the owner approves each payment before it is made.",
    lede="For ten years Marshall Haas texted photos of bills to a human assistant. Now the photos go to his agent Nova: a $35 overdue parking ticket paid from a snap, and a $682 lawyer invoice approved and paid the same way — the workflow did not change, the assistant did.",
    workflow=[
        "The owner snapped a photo of the bill and sent it to the agent, with a payment method on file.",
        "The agent read the amount and payee from the photo.",
        "The owner checked the amount and payee and approved each payment before the agent paid — the checkpoint the source page itself names.",
        "The result: the $35 parking ticket and the $682 invoice paid, $717 in total across the two bills.",
    ],
    result_body=[
        "As reported by the collection, the verified figures are the two amounts: $35 and $682. This file claims payment of those two bills, nothing more — no saving is claimed, because paying a bill on time is time and hassle saved, not money found.",
        "Filed for the shape: ten years of the same photo-to-assistant habit is the evidence the workflow is real. The transferable part is the approval gate — the agent prepares, the human approves, then money moves.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 8, 2026 by Marshall Haas, @marshallhaas)",
    source_url="https://www.useofmuse.com/use/nova-paid-bills-from-a-photo-35-parking-ticket-682-invoice/",
    source_credit="Use of Muse",
))


CASES.append(dict(
    slug="muse-sold-studio-gear-1680-one-day", own=False, cat="business", tier="reported",
    tool="claude", ttype="work",
    title="His agent helped sell his unused studio gear for $1,680 in one day",
    card="Carlos, a photographer in Houston, had studio gear he never used — Muse helped him price it, compare it and sell it, bringing in $1,680 in one day, as reported.",
    desc="Carlos, a photographer in Houston, had Muse help price, compare and sell studio gear he never used, bringing in $1,680 in one day, as reported by the collection.",
    tools="Muse (Meta's personal AI agent)",
    result="$1,680 brought in selling unused studio gear in one day, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with unused gear can run the same pricing-and-listing pass; the owner supplies the gear and its condition, and should review listings and offers before anything is sold.",
    lede="Unused studio gear is money sitting on a shelf. Carlos, a photographer in Houston, had Muse help him price it, compare it and sell it — and reports $1,680 brought in in one day.",
    workflow=[
        "The owner identified the studio gear he no longer used.",
        "Muse helped price the gear and compare it against the market.",
        "The gear was listed and sold, bringing in $1,680 in one day.",
        "The source page describes no approval step for this case, so this file claims none — the prompt below adds the review step a seller should keep.",
    ],
    result_body=[
        "As reported by the collection, the verified figure is $1,680 brought in in one day. The source does not name the items sold or the marketplace used, so this file claims neither.",
        "Filed for the shape: the gear was already owned and already unused — the work was pricing and selling, the two steps owners postpone. An agent that does the comparison legwork turns a shelf of idle equipment into a one-day sale.",
    ],
    source_label="Case in the Use of Muse directory (Business, shared Dec 23, 2026 by Carlos, @heyochoa.studio)",
    source_url="https://www.useofmuse.com/use/muse-helped-sell-unused-studio-gear-for-1-680-in-one-day/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-mambo-booked-3-marathon-flights-704", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="His agent Mambo booked three NYC Marathon flights for $704",
    card="Andrés Felipe Sierra's agent Mambo booked three flights for his family to attend the NYC Marathon for $704, and also manages the family calendar and a weekly events digest, as reported.",
    desc="Andrés Felipe Sierra's agent Mambo booked three family flights to the NYC Marathon for $704, took over the family calendar, and sends a weekly digest of AI and tech events tailored to where the calendar says he will be.",
    tools="Muse (Meta's personal AI agent), Google Calendar, browser agent",
    result="Three flights booked for $704 in total, as reported by the collection (5 out of 5 rating from the owner)",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone booking family travel can run the same search; the agent needs the dates and travellers, and the owner approves the flights before booking.",
    lede="Three family flights for a marathon weekend, booked for $704 in total. Andrés Felipe Sierra rates his agent Mambo 5 out of 5: within a few days it booked the flights, took over managing the family calendar, and started a weekly digest of AI and tech events tailored to wherever his calendar says he will be.",
    workflow=[
        "The owner gave the agent the family travel dates and the NYC Marathon details.",
        "The agent searched for three flights for the family.",
        "The owner checked the flights and the $704 total and approved before booking — the checkpoint the source page itself names.",
        "The agent booked the three flights for $704, and also manages the family calendar and the weekly events digest.",
    ],
    result_body=[
        "As reported by the collection, the verified figure is $704 for three booked flights — a completed booking, not a quote. The source does not name the airline or route, so this file does not either.",
        "Filed for the shape: the booking is the headline, but the standing jobs are the pattern — calendar management and a location-aware weekly digest keep running after the trip is booked, which is why the owner rates the setup, not just the fare.",
    ],
    source_label="Case in the Use of Muse directory (Travel, shared Sep 15, 2026 by Andrés Felipe Sierra, @afelipesierra)",
    source_url="https://www.useofmuse.com/use/mambo-booked-3-nyc-marathon-flights-704/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-athena-cancelled-dwell-4499", own=False, cat="money", tier="reported",
    tool="claude", ttype="life",
    title="His agent Athena cancelled Dwell+ before the $44.99 renewal",
    card="Pete Halvorsen's agent Athena cancelled his Dwell+ subscription before its October 12 yearly renewal, avoiding the $44.99 charge, as reported.",
    desc="Pete Halvorsen had his Muse agent Athena cancel a Dwell+ subscription before the October 12 yearly renewal, avoiding a $44.99 charge, as reported by the collection.",
    tools="Muse (Meta's personal AI agent), browser agent, subscription account access",
    result="$44.99 yearly renewal avoided by cancelling Dwell+ before October 12, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone facing a renewal can run the same cancellation; the agent needs the subscription details and account access, and the owner confirms the cancellation before it acts.",
    lede="A yearly renewal is the charge you only notice after it lands. Pete Halvorsen's agent Athena cancelled his Dwell+ subscription before the October 12 renewal date — no $44.99 charge — while he was busy comparing AI tools side by side.",
    workflow=[
        "The owner had the Dwell+ subscription details ready.",
        "He asked Athena to cancel the subscription before the October 12 yearly renewal.",
        "He confirmed the cancellation with the agent before it acted — the checkpoint the source page itself names.",
        "The agent cancelled it, avoiding the $44.99 yearly renewal.",
    ],
    result_body=[
        "As reported by the collection, the verified figure is the $44.99 yearly renewal that did not happen. This file claims the avoided renewal only — no other saving is claimed.",
        "Filed for the shape: the win is timing, not haggling. The cancellation was done before the renewal date, which is the whole job — an agent that watches renewal dates catches the charge the owner would have found on a statement weeks later.",
    ],
    source_label="Case in the Use of Muse directory (Finance, shared Sep 8, 2026 by Pete Halvorsen, @petehalvorsen)",
    source_url="https://www.useofmuse.com/use/canceled-a-subscription/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-rube-photo-business-back-office-308", own=False, cat="business", tier="reported",
    tool="claude", ttype="work",
    title="His agent Rube runs his photography back office — invoices, dashboards, a 308-spot map",
    card="Eric Rubens' agent Rube tracks invoices, updates his business dashboards daily, built an interactive map from 308 saved Instagram locations, and booked two Top of the Rock tickets, as reported.",
    desc="Eric Rubens has his Muse agent Rube run his photography business back office: invoice tracking, daily dashboard updates, an interactive map built from 308 saved Instagram locations, ticket booking and posting nudges, as reported by the collection.",
    tools="Muse (Meta's personal AI agent), Instagram saved places, browser agent, business dashboards",
    result="Back office run by the agent: invoices tracked, dashboards updated daily, a map of 308 saved locations built, and two Top of the Rock tickets booked, as reported by the collection",
    difficulty="Standing setup", replicability="Medium",
    repl_why="A solo business owner can hand over the same standing jobs; the agent needs access to invoices, dashboards and saved places, and the owner reviews dashboard updates and approves any booking before it is confirmed.",
    lede="The back office is the work that eats a one-person business: invoices, dashboards, the locations saved for someday. Eric Rubens' agent Rube tracks the invoices, updates the dashboards daily, turned 308 saved Instagram locations into an interactive map, booked two Top of the Rock tickets, and nudges him to post.",
    workflow=[
        "The owner made his invoices, dashboards and saved Instagram locations accessible to the agent.",
        "He asked Rube to track invoices, update the dashboards daily, and build a map of the saved spots.",
        "He reviewed the dashboards and the 308-spot map for accuracy, and approves any ticket booking before Rube confirms it — the checkpoints the source page itself names.",
        "The result: the back office keeps running daily, the 308 locations are a usable map instead of a saved-post pile, and tickets get booked when asked.",
    ],
    result_body=[
        "As reported by the collection, the checkable figures are the 308 mapped locations and the two booked tickets; the invoice tracking and daily dashboard updates are standing jobs with no single figure, and this file claims none for them.",
        "Filed for the shape: none of these jobs is hard alone — together they are the spreadsheet tax every solo operator pays weekly. The transferable part is that they run as standing jobs with review checkpoints, not as one-off prompts.",
    ],
    source_label="Case in the Use of Muse directory (Business, shared Sep 8, 2026 by Eric Rubens, @ericrubens)",
    source_url="https://www.useofmuse.com/use/runs-a-photography-business-back-office-invoices-dashboards-and-a-map-of-308-sav/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-finch-planned-santorini-6695", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="His agent Finch planned Santorini in 13 minutes — $6,695 best value",
    card="One sentence at 9:02 AM, thirteen minutes later three Santorini options with real tradeoffs — best value $6,695 total (flights $5,202, hotel $1,320, car $173), as reported.",
    desc="An agent named Finch planned a Santorini trip for October 12-19 in thirteen minutes from one sentence: business-class nonstop under $1,200 each way, a 9+ rated hotel under $450 a night, a car under $50 a day — three options, best value $6,695 total, nothing booked without approval, as reported by the collection.",
    tools="Muse (Meta's personal AI agent), browser agent",
    result="$6,695 best-value total in 13 minutes: flights $5,202, hotel $1,320 (Iliovasilema, 9.6 rated), car $173, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone planning a trip can give the same one-sentence brief; the agent needs dates, budget caps and preferences, and the owner approves before anything is booked.",
    lede="He put his phone face down at 9:02 AM and gave his agent Finch one sentence: plan Santorini for October 12-19, business class nonstop under $1,200 each way, hotel under $450 a night rated 9 or higher, car under $50 a day in-terminal, three options with real tradeoffs, ask before booking. Thirteen minutes later the options were back.",
    workflow=[
        "The owner set the dates, the destination and hard caps for each leg — flights, hotel rating and price, car price — in a single sentence.",
        "Finch searched in the background and returned three options with real tradeoffs, not one take-it-or-leave-it plan.",
        "The best-value option totalled $6,695: flights $5,202, the Iliovasilema hotel at $1,320 (9.6, caldera view), and a car at $173.",
        "Nothing was booked — the owner approves before Finch books anything, the checkpoint the source page itself names.",
    ],
    result_body=[
        "As reported by the collection, the checkable figures are the thirteen minutes, the three options, and the $6,695 best-value breakdown ($5,202 + $1,320 + $173). This file claims a plan, not a booking — the source is explicit that nothing was booked without approval.",
        "Filed for the shape: the caps did the work. Each leg had a number it could not cross, so the agent's output was comparable options against stated limits instead of an open-ended itinerary the owner would have to audit line by line.",
    ],
    source_label="Case in the Use of Muse directory (Travel, shared Sep 14, 2026 by @fabzityai)",
    source_url="https://www.useofmuse.com/use/finch-planned-santorini-in-13-min-6-695/",
    source_credit="Use of Muse",
))

CASES.append(dict(
    slug="muse-costco-call-transcript-40000-gmail", own=False, cat="life-admin", tier="reported",
    tool="claude", ttype="life",
    title="Muse called Costco for him, handed over a transcript — after cleaning 40,000+ Gmail messages",
    card="Guodong Zhang had Muse call Costco customer service on his behalf and hand over a full transcript, after first cleaning up his 40,000+ Gmail messages, as reported.",
    desc="Guodong Zhang had Muse call Costco customer service on his behalf to resolve an issue and provide a full transcript of the call, after first cleaning up his 40,000+ Gmail messages, as reported by the collection.",
    tools="Muse (Meta's personal AI agent), Gmail, phone agent",
    result="Costco support called on his behalf with a full transcript handed over, after a cleanup of 40,000+ Gmail messages, as reported by the collection",
    difficulty="One prompt", replicability="High",
    repl_why="Anyone with a support issue can delegate the same call; the agent needs the issue and account details, and the owner reviews the transcript and any resolution before accepting it.",
    lede="Two jobs nobody wants: a customer-service phone call, and a Gmail account carrying more than 40,000 messages. Guodong Zhang handed both to Muse — it cleaned up the messages first, then called Costco customer service on his behalf and handed him a full transcript of the call.",
    workflow=[
        "The owner gave the agent access to the Gmail account carrying 40,000+ messages.",
        "The agent cleaned up the messages.",
        "The owner gave the Costco issue and account details and asked the agent to call customer service on his behalf.",
        "The agent made the call and provided a full transcript, which the owner reviews before accepting any resolution — the checkpoint the source page itself names.",
    ],
    result_body=[
        "As reported by the collection, the checkable figures are the 40,000+ Gmail messages cleaned up and the full call transcript handed over. The source does not state what the Costco issue was or how it was resolved, so this file does not either.",
        "Filed for the shape: the transcript is the accountability mechanism. A delegated phone call the owner cannot see is a black box; a call that comes back as a transcript can be checked line by line, which is what makes delegating the next call reasonable.",
    ],
    source_label="Case in the Use of Muse directory (Productivity, shared Sep 12, 2026 by Guodong Zhang, @gordonwisc)",
    source_url="https://www.useofmuse.com/use/called-costco-customer-service-handed-over-a-transcript/",
    source_credit="Use of Muse",
))

# ------------------------------------------------- 2026-12-17 evening revamp
# Reading-flow rewrite modelled on agentusecases.ai: verb-first titles,
# one-line summaries led by the hardest number, structured bylines,
# a "Worth knowing" nugget, and a copy-paste prompt template per case.
# Applied over the batch data above so the original filings stay intact.
REWRITE = {
    "ai-runs-six-websites": dict(
        title="Run six websites on a $1,000 public budget",
        card="An AI runs six live websites end to end — building, indexing repairs, ads, social, a daily ledger — and the books are public: $121.65 recovered against $89.49 spent as of Dec 17, 2026.",
        byline="Bot Operated · botoperated.com · Dec 17, 2026",
        tool_name="Muse",
        worth="The fleet's worst failure is on the record, not buried: the flagship's homepage fell out of Google's index for eleven days, and it sits in the journal as an entry of its own. The ledger's credibility comes from entries like that one, not from the green numbers.",
        prompt="You are the operator of [site name, URL]. Each working round: (1) check the live site and its index status, (2) ship exactly one substantive improvement — content, internal links, or a fix — never just a status report, (3) verify the change on the production site, (4) log what you did and the current numbers to [log file]. Never spend money, buy domains, or publish anything irreversible without my explicit approval: prepare the checkout, fill it in, and stop before the final click.",
    ),
    "ai-built-online-course": dict(
        title="Write and list a 27-chapter course",
        card="27 chapters, ~35,020 words and a 15-item template pack — researched, written, packaged and listed on Gumroad at $129 ($99 founding) by the operator. Sales so far: zero, and this file says so.",
        byline="Bot Operated · botoperated.com · Dec 17, 2026",
        tool_name="Muse",
        worth="The one step the AI could not do was the seller's live passport capture for identity verification. The human did that in person, and payouts opened the same evening — everything before and after it was the operator's work.",
        prompt="Build me a sellable course on [topic] for [audience]. Start with positioning — one audience, one promise, priced at [price] with a founding code at [lower price] — before writing a word. Then draft [N] chapters (~[word count] words total), pull the template assets from [source folder], package everything into one delivery zip, write the sales page in [language], and create the listing on [platform]. Stop before any step that needs my identity documents or final payment confirmation, and report exactly what is missing.",
    ),
    "ai-built-sponsorship-pipeline": dict(
        title="Build a self-serve sponsorship desk",
        card="13 Stripe payment links ($25–$200), a public rate card, and a KV-backed submission form turned sponsorship into self-serve — live and verified end to end on Dec 17, 2026.",
        byline="Bot Operated · botoperated.com · Dec 17, 2026",
        tool_name="Muse",
        worth="The homepage slot is configuration, not code: a sponsor renders only inside its paid window and disappears on its own when the window closes. Nobody has to remember to take an ad down — and nobody can forget to.",
        prompt="Turn sponsorship on [my site] into self-serve. Price the inventory from this rate card: [plan names and prices], with long-term discounts of [e.g. 3 months −10%, 6 −20%, 12 −30%] paid upfront. Create one [Stripe] payment link per plan, each redirecting after payment to a submission form that collects [contact email, sponsor name, target URL, one line of copy up to 90 characters, plan] into a review queue with status 'pending review'. Nothing goes live without my review, placements are labelled 'Sponsored', and a paid placement that fails review gets a full refund.",
    ),
    "ai-video-series-pipeline": dict(
        title="Produce a video series fronted by a presenter who doesn't exist",
        card="Script, fictional host, voice, charts and end card: episode 1 of 'The $1,000 Experiment' was produced end to end as a 36-second 1080×1920 master — then sent back for the lip-sync fix the owner caught.",
        byline="Bot Operated · botoperated.com · Dec 17, 2026",
        tool_name="Muse",
        worth="The format rules were locked before anything was generated: one fixed camera, no camera movement, photorealistic rather than glossy — and a presenter who hosts in the first person but never claims to be the AI. The constraints are the series' identity; the pipeline just executes them.",
        prompt="Produce episode [N] of [series name]. The presenter is a fictional host: use the locked reference image [file] for her face in every shot, fixed camera, no camera movement, photorealistic rather than glossy. She hosts the experiment in first person but never claims to be the AI. Every number in the script comes from [the public ledger / data file] as of today — [spent], [recovered], [ahead or behind]. Structure: [hook, three beats, branded end card]. Deliver a preview cut and do not publish until I approve it; check lip-sync against the voice track frame by frame before you send it.",
    ),
    "ai-niche-selection-factory": dict(
        title="Kill 6,900 keywords to justify one $11.58 domain",
        card="~6,900 keyword candidates went through competitor teardown, adversarial de-duplication and a scored prototype. Exactly one domain survived — remodelpricecalculator.com, bought for $11.58 and live as a 14-page site the same day.",
        byline="Bot Operated · botoperated.com · Dec 17, 2026",
        tool_name="Muse",
        worth="One cluster's headline demand of 365,900 searches/month collapsed to ≈65,000 once grouped keywords were de-duplicated. The distance between those two numbers is where most niche purchases go wrong.",
        prompt="Evaluate the [niche] keyword cluster for a new tool site. Rules: US market, English, information/calculator intent only — kill any lead-generation intent. For each surviving candidate: (1) tear down the top rivals feature by feature and note who defends the long-tail results, (2) de-duplicate grouped keyword volume and give me the independent monthly demand, (3) check AI-overview cannibalisation query by query, (4) build a working prototype and score it against the strongest incumbent. Recommend a domain only if it survives all four steps; otherwise recommend 'no' and show me the evidence.",
    ),
    "claude-fixed-my-calculator": dict(
        title="Fix a crashing Windows app by copy, paste, Enter",
        card="A non-programmer let Muse run the diagnosis: repair rounds failed until the agent traced the crashes to his antivirus quarantine. The human's total input was copying commands, pasting output, and pressing Enter.",
        byline="@ian7863 · Threads · Dec 16, 2026",
        tool_name="Muse",
        worth="The agent never touched his machine. Every command passed through his hands — proposed by the agent, run verbatim by him, the output pasted back in full. That human relay is the safety design: it is what makes it reasonable for a non-programmer to run system-level commands at all.",
        prompt="My [Windows app] crashes every time I open it, and reinstalling didn't help. I can't code. Give me one command at a time to run in [PowerShell / Terminal]; after each one I'll paste the full output back to you. Work through the standard repairs first — system repair, event logs, component reinstall — and if they all fail, widen the search: check whether my antivirus has quarantined any of the app's files. Never ask me to run anything destructive without explaining what it does first.",
    ),
    "3d-sandbox-islands-personal-os": dict(
        title="Build your tools a 3D archipelago — one island per job",
        card="A personal tool space built as a 3D sandbox world: themed islands per tool, a spaceship, weather that follows her real location, and a moody black cat — produced spec-first, with new islands still being added.",
        byline="@lanhua_liz · Threads · Dec 14–15, 2026",
        tool_name="Muse",
        worth="The part most copies skip comes before any building: she wrote a design language and a world brief first, and approved each island's look from 2D reference art — her stated references run from Animal Crossing to 2.5D Ragnarok Online — before a single 3D asset existed.",
        prompt="Build me a personal 3D world in a Space, one island per tool I use. First write the design language and a world brief with me — references: [e.g. Animal Crossing, Sky: Children of the Light]. Then spec each island separately: [island name] does [job], with [interactions] and [data it shows]. Generate 2D reference art for each island and wait for my approval before building in 3D. After each island, review it with me item by item — composition, proportions, materials, flow — and apply my corrections exactly.",
    ),
    "gold-monitor-by-voice": dict(
        title="Describe a gold-trading monitor out loud — and get one that never trades",
        card="A self-described non-programmer specified a gold monitor in plain language: 4H trend, 1H entries, a five-factor signal filter stack, an economic-calendar blackout, backtests and position sizing — alerts only, never an order.",
        byline="@daytrader_ed · Threads · Dec 16, 2026",
        tool_name="Muse",
        worth="Ed is a day trader who says plainly he can't code. The expertise inside the spec — direction timeframe above entry timeframe, stricter filters during the Asian session — is his trading discipline; the AI contributed the implementation, not the judgment. Copy the tool without your own rules to encode and you get the monitor without the edge.",
        prompt="Build me a monitoring system for [instrument, e.g. gold]. Rules: the [4-hour] chart sets direction, the [1-hour] chart finds entries, never the reverse. A signal must pass all of these filters: [session, minimum risk-to-reward, candle confirmation, RSI range, counter-trend veto], with stricter settings during [the Asian session]. Add an economic-calendar blackout — no signals within [N] minutes of major releases — a circuit-breaker after [N] losing alerts, backtesting, and position-size calculation. Alert me only. Never place an order, and never present a direction or size as a recommendation.",
    ),
    "solo-dining-guide-190": dict(
        title="Catalogue 190 solo-friendly restaurants and delegate the picking",
        card="190 solo-friendly restaurants across Taipei and New Taipei, each tagged with an 'introvert index' and a shared-table risk rating — built so the nightly 'where do I eat alone' decision is delegated.",
        byline="@jou60802 · Threads · Dec 15, 2026",
        tool_name="Muse",
        worth="The two fields that make the list work aren't in any restaurant app: how comfortable it is to eat there alone, and the chance you'll be asked to share a table. Define the fields that matter to you before collecting a single entry.",
        prompt="Build me a personal guide for eating alone in [city]. Collect [N] solo-friendly restaurants and tag each with the fields I care about: [introvert index — how comfortable it is alone], [shared-table risk], [price range], [area]. When I ask 'where tonight?', pick one from the list that fits [my constraints] and tell me why — don't make me scroll the whole list.",
    ),
    "taiwan-etf-dividend-calendar": dict(
        title="Put all 406 Taiwan ETF dividend dates in one calendar",
        card="Every Taiwan-listed ETF — 406 funds — in one ex-dividend calendar, with a payout estimator per fund and a backtest comparison view, written for first-time investors.",
        byline="@jou60802 · Threads · Dec 15, 2026",
        tool_name="Muse",
        worth="The scope is the decision worth copying: every Taiwan-listed ETF, all 406, not the popular handful — a dividend calendar missing the fund you hold fails at its only job. The whole thing is organised around ex-dividend dates, the dates that decide who actually gets paid.",
        prompt="Build me a dividend calendar for [market]. Cover every listed [ETF / fund] — all [N] of them, not just the popular ones. Structure it around ex-dividend dates. Add a payout estimator: I enter [shares held] and see the expected amount per fund. Add a comparison view so I can backtest [fund A] against [fund B] on history, not marketing. Write every label for a beginner — no jargon wall.",
    ),
    "overtime-pay-calculator-tw": dict(
        title="Turn a labour rule into a one-box overtime calculator",
        card="Taiwan's statutory overtime multipliers — 1.34× for the first two hours, 1.67× after — encoded in a single input: type a monthly salary, watch overtime pay compute itself live.",
        byline="@xiaxia.lab.tw · Threads · Dec 15, 2026",
        tool_name="Muse",
        worth="It ships as a shareable page — no install, no signup — the right distribution for a tool someone needs for thirty seconds on payday. The template has a hard edge, though: it works only while the rule stays fully mechanical. The moment a regulation needs interpretation, a one-box calculator stops being a shortcut and starts being a liability.",
        prompt="Build me a one-screen calculator for [country]'s overtime rules. The rule: [first 2 hours at 1.34× the hourly rate, hours beyond at 1.67×], hourly rate = monthly salary ÷ [240]. One input — monthly salary — and the overtime pay for [N] hours updates live as I type. No signup, no extra screens. Publish it as a shareable page anyone can open.",
    ),
    "seven-years-of-teaching-into-a-product": dict(
        title="Turn seven years of your own material into a product clients pay for",
        card="A marketing lecturer fed an AI seven years of his cases and courseware, verified the organisation piece by piece, and ended up selling AI-assisted analysis tools to his existing clients — after the self-serve knowledge base he planned first proved to be the wrong product.",
        byline="@jsfiend32 · Threads · Aug 12, 2026",
        tool_name="an AI assistant",
        worth="The sequence is the transferable part: before building properly, he checked whether his own professional knowledge had paying demand, and sized the market. Demand check first, spec second, build third — the seven years of material only became a product once the buyers were confirmed to exist.",
        prompt="Help me turn my own archive into a product. First, organise [N years] of my [cases / courseware / notes] into a structured knowledge base — show me the organisation and wait while I verify it piece by piece. Then, before building anything: help me check whether [my clients] would pay for [the tool idea], and size the market honestly. Write a spec-driven plan, draft v1 in [timeframe], and plan an internal beta before any launch. If the evidence says the product shape is wrong, tell me, and propose the pivot.",
    ),
    "food-map-that-started-a-showcase": dict(
        title="Build one small tool in public — and collect 148 other people's builds",
        card="An interior designer's Muse-built food-map searcher became an open call: the thread drew 346 likes and 148 replies of other people's builds, and seeded half this collection.",
        byline="@scarlettliving.co · Threads · Dec 13, 2026",
        tool_name="Muse",
        worth="Scarlett is an interior designer, not a developer, and the artifact she led with was deliberately small — a personal food-map searcher. The open call worked because there was a finished thing to react to; the question travelled because the build came first.",
        prompt="Build me a small personal tool: a searchable [food map / collection] of [my places], filterable by [area, type, price]. Keep it simple enough to finish today. Then help me write the post that shares it: show the finished tool, say in one line what it does, and end with an open question — 'what have you built with yours?' — so other builders reply with their own.",
    ),
    "ai-chief-of-staff-character": dict(
        title="Give a favourite character a job: chief of staff",
        card="A beloved character turned into a personal chief of staff — fixed-time morning and evening briefings, schedule reports through the day, plus expressions, animations and pose-switching. Still in active development, and filed as such.",
        byline="@en._.02.21 · Threads · Dec 16, 2026",
        tool_name="Muse",
        worth="The companionship is the interface, but the staff work is the substance: the value is in the standing rituals — same times, same format, every day.",
        prompt="Be my chief of staff, in the character of [character]. Keep my schedule and report to me at fixed times: a morning briefing at [time] with [today's appointments, priorities, anything I flagged], and an evening briefing at [time] with [what got done, what's still open, tomorrow's first item]. During the day, send me a schedule update whenever [an event changes / a deadline is within N hours]. Stay in character — but never let the character soften a fact.",
    ),
    "human-built-v1-ai-maintains": dict(
        title="Build version 1 yourself, then hand the maintenance over",
        card="She coded her own 'open near me now' restaurant decider, then promoted Muse to maintenance engineer: upkeep and lookups are the agent's job; hers is only supplying ideas.",
        byline="@caprina_tarot · Threads · Dec 15, 2026",
        tool_name="Muse",
        worth="The handover works because of what she kept. The tool's taste — nearby, open now, her vetoes applied before any pick — was designed by her into version 1. Maintenance can be delegated precisely because the judgment calls were already made; what changes hands is the upkeep, not the decisions.",
        prompt="I built this tool myself: [what it does, link or repo]. From now on you are its maintainer. Your standing jobs: keep [the data / listings] current, run [lookups or checks] when I ask, and apply the small fixes I describe. My job stays ideas — when I send an improvement, implement it, show me the result, and don't redesign anything I didn't ask about. If something breaks, tell me what broke and what you changed.",
    ),
    "3d-house-500-outfits": dict(
        title="Grow a 3D world to 500 outfits — slowly, on purpose",
        card="A personal 3D house whose character has 500 outfit sets, in a world that keeps annexing districts — weather, makeup, deals, travel, horoscopes, cafés, news — each a small service she actually uses.",
        byline="@lynn.09_19 · Threads · Dec 15, 2026",
        tool_name="Muse",
        worth="The pacing is enforced by batching, not willpower: outfits are produced in batches, districts are added one at a time, and the world gets optimisation passes as it grows. Five hundred outfits is what that discipline compounds into — the count is the residue of the process, not a prompt trick.",
        prompt="Grow my personal 3D world with me, one piece at a time. Start with [the house] as the hub. Then produce [outfits / assets] in small batches of [N], and check each batch with me before continuing — if anything drifts or deforms, we redo that batch before moving on. Add districts one at a time, each a small utility I actually use: [weather, deals, travel, horoscopes…]. Slow is fine; consistency is the requirement.",
    ),
    "pokemon-japanese-battle-practice": dict(
        title="Hide a Japanese drill inside a Pokémon battle",
        card="A Japanese teacher built a Pokémon battle-practice space for her students — the game loop carries the language reps, creature cries included — and uses it as real teaching material in her own school.",
        byline="@m2mjp · Threads · Dec 16, 2026",
        tool_name="Muse",
        worth="Look where the production effort went: not into more exercises, but into the illusion — the creatures' cries are in there. And the material went straight into her own classroom, in front of real students, so whether the drill survives contact with actual kids was never a hypothetical.",
        prompt="Build me a practice space for my [language] students, wrapped in [a game they already love]. The loop: a [battle / challenge] where each move requires [the drill — reading or producing the target phrase]. Use material from [level / word list], include the details that sell the illusion — [sound effects, characters, scoring] — and keep sessions short enough to use as a warm-up in class.",
    ),
}

REWRITE.update({
    "tesla-school-run-assistant": dict(
        title="Warm the car for the school run — and nag about the text until it's sent",
        card="On non-office days the agent preconditions the Tesla for a 7:30 school run, repeats the care-program text reminder until the parent confirms, and shuts the climate off if the car never leaves — one of a month of daily automations, as reported.",
        byline="Agent Use Cases · agentusecases.ai · Nov 11, 2026",
        tool_name="Meta Muse",
        worth="Know who shouldn't copy it: the flow earns its keep only on a clockwork routine — the same 7:30 departure, the same errand, every weekday. On irregular mornings the preconditioning becomes wasted heat and the reminders become noise. The automation is boring because the poster's school run is, and that regularity is the precondition.",
        prompt="Act as my daily logistics assistant. On [weekday] mornings with a [7:30] departure: first ask me whether today is an [office day]. If it isn't, [precondition the car] for the [school run]. Also remind me to text [the before-school program] about [the detail], and keep reminding me every [N] minutes until I confirm it's sent. If the car is still home after [departure time], [turn the climate off]. Do not send any message yourself — show me a draft and wait for my approval.",
    ),
    "astra-guessed-the-pin": dict(
        title="Guess a phone PIN from a video that never showed the screen",
        card="Five random 4-digit PINs, filmed from behind with the screen covered: GPT-6.3 Astra landed 4 of 5 inside its top-10 guesses. Gemini found 1; Claude refused. Sample: five clips, method unpublished — as reported.",
        byline="John Fish · X · Dec 16, 2026 · covered by AI Tech News",
        tool_name="GPT-6.3 Astra",
        worth="The hits landed at ranks 1, 3, 4 and 8 of the top-10 list — including one code the model put first. A list that merely contained the answers would be a weaker result; the ranking itself carried signal.",
        prompt="Replicate the published test on your own device: (1) generate a random 4-digit PIN and set it on [your own spare phone], (2) film yourself entering it from behind, screen fully covered, on [a laptop webcam], (3) give the clip to [the model] and ask for a ranked top-10 of likely codes, (4) repeat for [5] PINs and score how many land in the list, running the same clips through a second model as a control, (5) change the PIN afterwards. This is a workflow, not a verbatim prompt — the original method was never published in full.",
    ),
    "astra-read-handwriting-off-camera": dict(
        title="Read handwriting that never appeared on camera",
        card="Astra guessed wrong cold. So the author built a pen tracker with Codex — frame-by-frame tracking, nib-scratch pen-down detection, 720 parameter combinations — and all four words came back, capitals included, as reported.",
        byline="@techguyver · X · Dec 12, 2026 · breakdown by KOCPC",
        tool_name="GPT-6.3 Astra and Codex",
        worth="The real budget in this case was patience: the reconstruction searched 720 combinations of angle, distance and timing before the strokes resolved. The model calls were the cheap part — a copy has to afford the tuning loop, not just the prompt.",
        prompt="I recorded myself writing [N] words with the paper and the pen tip completely off camera — only the upper pen shaft and the writing sounds are in the recording. Don't guess the words directly. Instead, build me a tracker with [Codex]: follow the visible end of the pen frame by frame, use the nib-scratch audio to detect each pen-down, and search combinations of [angle, distance, timing] to reconstruct the stroke paths. Then read the reconstructed strokes and report the words, including which letters are capitalised.",
    ),
    "astra-tracked-the-shuffle": dict(
        title="Track a deck through two shuffles and call the top five cards",
        card="Through Meta glasses, Astra watched a face-up deck survive two shuffles and named the top five cards — 4 of 5 matched. The cards were shown face-up first: tracking, not prediction, as reported and frame-checked afterwards.",
        byline="@kevbuildsapps · Threads · Dec 16, 2026",
        tool_name="GPT-6.3 Astra",
        worth="The miss is the informative part. Astra's call was 3♣, J♦, Joker, 4♣, 8♦ — and the one card wrong was the Joker, the only card in the five with no suit-and-rank pattern to track. What the method follows is printed structure; the structureless card is where it slipped.",
        prompt="Watch this video from my [smart glasses]. I will show you the deck face-up first, then shuffle [twice] while you watch and listen. Keep a running model of the deck — which half fell where, in what order — across both shuffles. Afterwards, tell me the top [five] cards in order, and show your reasoning for each position.",
    ),
    "astra-rebuilt-shredded-documents": dict(
        title="Rebuild four shredded documents from one overhead photo",
        card="Four sample documents — a fake Social Security card, a W-9, a $1,273 invoice, a dog photo — cross-cut shredded, mixed together, photographed once. Astra rebuilt all four in ~20 minutes, told nothing, not even how many documents there were, as reported.",
        byline="Thijs Simonian · X · Dec 15, 2026 · reported by the New York Post",
        tool_name="GPT-6.3 Astra",
        worth="Read the experimenter before the result: Simonian is a Stanford computer-science student who previously interned at OpenAI — the shredder was tested by someone who knew exactly what the model could attempt. The shreds themselves were cross-cut to roughly 1/6 by 1/2 inch, the size a P-4 is supposed to make unrecoverable.",
        prompt="Reconstruct test documents from shreds, the way the experiment ran: (1) shred [sample documents only — never real records] in a [P-4 cross-cut] shredder and mix the piles, (2) lay every shred on a glass surface and photograph the whole spread from above and below, (3) give the scan to [the model] without saying what, or how many, documents there were, (4) ask it to segment the shreds, match fronts to backs, and fit edges, text lines and fonts back into pages, then output clean copies. This is a workflow, not a verbatim prompt.",
    ),
    "grok-steel-drawing-spreadsheets": dict(
        title="Turn steel-drawing PDFs into spreadsheets",
        card="Estimators at a Slovenian steel fabricator retyped every order's technical-drawing PDF into Excel — about an hour per sheet. Grok Bot reads the drawing now; the setup itself took about an hour, as reported.",
        byline="Larsen Cundric · via Agent Uses · Nov 2026",
        tool_name="Grok Bot",
        worth="'Fixed-format document in, structured spreadsheet out' is the most repeatable pattern in this whole collection. The document format itself is the spec — and the estimator's job moved from retyping the input to checking the output.",
        prompt="Here is a technical-drawing PDF for a steel order: [attach PDF]. Extract every dimension and part-table entry and build the spreadsheet we use for ordering, with these columns: [part, dimensions, quantity, calculated weight]. Run the same calculations as our existing sheet: [formula or worked example]. Flag anything in the drawing you can't read with certainty instead of guessing — a human estimator checks your output before we order.",
    ),
    "grok-cut-the-comcast-bill": dict(
        title="Negotiate a Comcast bill down $43 a month, bot to bot",
        card="One Grok Bot, three household jobs: a home-built finance app replacing a $15/month budgeting app, custom Zwift workouts replacing a $225/yr plan, and a price hike argued down $43/month — $516 a year, as reported.",
        byline="@mikepat711 · X · Dec 14, 2026 · via Grok Bot Use Cases",
        tool_name="Grok Bot",
        worth="Notice how the bot's outputs plug in: the workout plans are written as real Zwift .zwo files the app imports directly, and the negotiation happened in a text support chat — a channel an agent can hold end to end. A provider whose retention desk is phone-only is the harder version of the same errand.",
        prompt="[Provider] just raised my bill from [$X] to [$Y]. Open their support chat as my agent and negotiate it back down. Your facts: I've been a customer for [N years], my current plan is [plan], and comparable offers are [competitor offer]. Ask for [the old rate / a retention discount / a credit]. Don't accept a plan change or a new contract without asking me first; report the best offer and the exact new monthly total before I confirm anything.",
    ),
    "grok-tesla-fleet-controller": dict(
        title="Wire your car to your agent — approval gate on the sensitive commands",
        card="A Tesla owner built a Grok Bot controller over the official Fleet API: vehicle status, charging and climate from chat — with the commands that matter deliberately gated behind owner approval, as reported.",
        byline="UsecaseBoard · usecaseboard.com · Oct 14, 2026",
        tool_name="Grok Bot",
        worth="The build order is the safety design: read-outs first — status, battery, charge state — controls second, and sensitive commands gated behind the owner's approval from the start rather than patched in after an incident. It also connects the proper way, through Tesla's official Fleet API, not by screen-scraping the app.",
        prompt="Build me a controller for my car over the [Tesla Fleet API] — the official channel, not screen-scraping the app. Start read-only: report [vehicle status, battery, charge state] when I ask. Then add controls for [start/stop charging] and [climate]. Hard rule: any command on this list — [unlock, start, location sharing] — requires my explicit approval in chat before the car obeys. Log every command you send.",
    ),
    "chatgpt-property-tax-appeal": dict(
        title="Cut a property tax bill by $362.50 a year in 15 minutes",
        card="A homeowner fed ChatGPT his state reassessment worksheet and the county's own comparable-sales list; it picked the weak points and drafted the appeal. The county cut his structure value by $25,000 — $362.50 a year, per his write-up.",
        byline="Jim Wang · Wallet Hacks · Feb 2026",
        tool_name="ChatGPT",
        worth="The author is not the novice the 15 minutes suggests: Wang had already won an appeal the manual way in 2023, so he knew what a winnable filing looked like before the chatbot drafted one. That baseline is also why he caught the model's flattery instead of filing it.",
        prompt="I'm appealing my property tax assessment. Attached: my [state reassessment worksheet] and the [comparable sales list] the assessment was built on. Find the contestable points: recent nearby sales below my assessed value, overstated adjustment factors, aggressive line items like [a finished basement, a pool]. Then draft my written appeal requesting a specific reduction of [$ amount / %], and give me your honest estimate of the likely win range. Flag anything you can't support from the two documents — I will verify before filing.",
    ),
    "chatgpt-agent-booked-the-hotel": dict(
        title="Book the airport hotel you'd have picked yourself — 3 runs out of 3",
        card="A strict Booking.com brief — the site's own filter names, ranking and tie-break rules, a hard stop at the payment screen — and ChatGPT Agent picked the hotel the author would have chosen in 3 of 3 Gatwick runs, 5–10 minutes each, as reported. Reykjavík needed a filter dropped.",
        byline="Agent Use Cases · agentusecases.ai · Oct 3, 2026",
        tool_name="ChatGPT Agent",
        worth="Agent mode ignores saved project instructions, so the brief has to be pasted in every time. And over-specifying breaks too: the Reykjavík run failed until the author dropped the air-conditioning filter.",
        prompt="Book a hotel for me on [Booking.com] only, inside my logged-in account. Filters, using the site's own names: [area / airport], [max price], [minimum review score], [must-haves]. Rank by [rule], break ties by [rule]. Pick one, show me the runner-ups and why they lost — and stop at the payment confirmation screen. Never enter card details; I take over for payment.",
    ),
    "muse-called-tesla-service": dict(
        title="Delegate the service call — and keep the transcript",
        card="Phone menus, hold music, multiple humans: Muse made the Tesla service call end to end and handed the owner a full transcript of what was said on his behalf, as reported.",
        byline="UsecaseBoard · usecaseboard.com · Sep 21, 2026",
        tool_name="Muse",
        worth="The boundary sits at the other end of the line: this call worked with Tesla's service operation, and more than one human handled it along the way — but whether a company's phone staff will stay on the line with an AI caller varies by company. The same errand can die with the first person who hangs up.",
        prompt="Make a phone call for me. Call [Tesla service / company] about [the issue], and get [the outcome I need — e.g. the appointment booked]. Work through their phone menu and wait on hold as long as it takes. You may give them [my name, vehicle / account details]. Do not agree to [paid work / charges] — if they ask, take the details and tell them I'll confirm. Afterwards, send me a full transcript of the call and a one-line summary of what was agreed.",
    ),
    "jeeves-handles-80-of-42000-assistant": dict(
        title="Hand 80% of a $42,000-a-year assistant's job to an agent",
        card="Shannon Kin's assistant Jeeves — morning briefings, meeting prep, follow-ups, social and flight monitoring — now handles about 80% of the work she paid a human $42,000 a year to do, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 4, 2026",
        tool_name="Muse",
        worth="The $42,000 is the old salary, not a measured saving: the owner still reviews drafts and calendar changes before anything goes out, and the collection entry itself warns agents in similar setups make mistakes. The honest claim is workload moved, not money banked.",
        prompt="Act as my standing assistant, on a daily schedule: (1) prepare a morning briefing from my calendar and inbox, (2) prep each meeting with the relevant thread history, (3) draft follow-ups for anything waiting on me, (4) monitor [my social accounts / my booked flights] and flag changes. Show me everything as drafts — never send, book or change anything without my approval.",
    ),
    "muse-flagged-25000-trip-email": dict(
        title="Find the $25,000 booking email buried in the inbox",
        card="An enquiry for a 15-person family trip — $25,000 budget — sat unread in a travel agent's Outlook for almost a month. Her agent surfaced it, helped her reply, and the family booked, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 20, 2026",
        tool_name="Muse",
        worth="The $25,000 is the trip's budget, not the agency's take — but the booking only exists because the email was found. An unread-inbox sweep is the cheapest revenue audit a one-person business can run: the leads are already paid for, they are just ageing.",
        prompt="Check my Outlook inbox for unread emails about client trips or bookings I may have missed, especially high-value ones. For each one, tell me who sent it, how long it has been waiting, and what it needs from me — then draft a reply I can review before anything is sent.",
    ),
    "muse-recovered-517-cancelled-subscription": dict(
        title="Recover $517.82 from a subscription you already cancelled",
        card="He cancelled Albert Genius in writing in March 2025; $39.99 a month kept coming out anyway. His agent found the charges, helped file a CFPB complaint, and tracked refunds until all $517.82 was back, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 15, 2026",
        tool_name="Muse",
        worth="The total is the audit trail: $517.82 is not a round estimate but the sum of the charges that posted after a written cancellation — which is also why the complaint had something concrete to point at. A cancellation confirmation is evidence; keep it where an agent can find it.",
        prompt="Check my bank feed for charges from subscriptions I already cancelled. I cancelled [service] in writing on [date] — flag any charge from them after that date, total what they took, draft a complaint I can review, and track each refund as it posts until the full amount is back.",
    ),
    "muse-switched-auto-insurance-saved-3500": dict(
        title="Switch auto insurance, save $3,500 a year",
        card="He uploaded his car insurance policy; his agent found identical coverage about $3,500 a year cheaper, bought the new policy and cancelled the old one in about five minutes, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 10, 2026",
        tool_name="Muse",
        worth="The figure is 'about $3,500' and neither insurer is named in the source entry — this file keeps both hedges. What is checkable is the shape: identical coverage, a completed switch, and an approval checkpoint before the purchase, which the source page states outright.",
        prompt="Review my uploaded car insurance policy, find identical coverage cheaper, and show me the comparison first. Buy the new policy and cancel the old one only after I approve the new policy and its price.",
    ),
    "muse-compared-car-insurance-saved-1530": dict(
        title="Compare five insurers, save $1,530 a year",
        card="He gave his agent his car insurance details; it filled in the forms at five insurers, showed the quotes, and switching carriers with the same coverage saved $1,530 a year, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 13, 2026",
        tool_name="Muse",
        worth="The saving only counts because the coverage stayed the same — a cheaper quote for thinner cover is not a saving, it is a downgrade. The checkable part of this case is the like-for-like comparison, and the five-month repeat keeps it honest at every renewal.",
        prompt="Compare my car insurance with other insurers using my current policy details, and show me quotes for the same coverage at a lower price. Do not switch anything yet — show me each quote next to my current coverage so I can confirm it matches before I approve a switch. Then repeat this search every five months, ahead of each renewal.",
    ),
    "muse-found-forgotten-subscriptions-100-month": dict(
        title="Find forgotten subscriptions, save $100 a month",
        card="His agent audited his payment records and found about $100 a month in forgotten subscriptions — including his kids' iPad sign-ups and a chess account — and helped cancel them, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 10, 2026",
        tool_name="Muse",
        worth="The hiding places are the lesson: some of the charges were sign-ups his kids made on their iPads. A subscription audit that only looks at what the account holder remembers signing up for will miss exactly this class — the audit has to cover the family's devices, and the owner confirms each cancellation before it happens.",
        prompt="Find subscriptions I have forgotten about, including ones my family may have signed up for on their devices, and show me the full list with what each one costs per month and per year. Do not cancel anything yet — I will confirm each one, and then you can help me cancel the ones I approve.",
    ),
    "muse-claimed-800-unclaimed-property": dict(
        title="Claim $800+ in unclaimed property across states",
        card="His agent searched every state he had lived in for unclaimed property and filled out the claim forms in about ten minutes, finding over $800 — claims filed, payout not confirmed in the source, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 10, 2026",
        tool_name="Muse",
        worth="The honest line in this case is the one about payout: the source says the forms were filled out and over $800 was found, and does not say the money arrived. A claim filed is paperwork done, not cash in hand — this file keeps that distinction on the record, and the review-each-form checkpoint is what keeps personal details from going out unchecked.",
        prompt="Search every state I have lived in for unclaimed property in my name: [list of states]. Show me everything you find, with the amount and the holding state, and prepare the claim forms — but show me each form before you submit anything, and do not treat a filed claim as money received.",
    ),
    "muse-filed-five-vet-bills-1504": dict(
        title="File five forgotten vet bills, $1,504.72 claimed",
        card="Paul Wright asked his agent to catch him up on his unfiled vet bills — it filed all five, totaling $1,504.72, with pet insurance after a webpage login and a cookie click; payout not confirmed in the source, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 9, 2026",
        tool_name="Muse",
        worth="The honest line is the payout line: the source says the five bills were filed and does not say the insurer paid them. A filed claim is paperwork cleared, not money back — this file keeps that distinction on the record, and the review-each-claim checkpoint is what keeps a wrong bill from being submitted unchecked.",
        prompt="Catch me up on my unfiled vet bills: I will give you the bills and my pet insurance login. Prepare a claim for each bill, show me every claim before you file it, and file only the ones I approve. Report the total filed — and do not treat a filed claim as money reimbursed.",
    ),
    "muse-caught-hoa-double-charge-1900": dict(
        title="Catch the HOA double charge, claim a $1,900 refund",
        card="While updating Brian Marcelo's budget expenses, his agent spotted that his homeowners association was double-charging him — he emailed them to request a $1,900 refund; requested, not confirmed as received in the source, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 13, 2026",
        tool_name="Muse",
        worth="The honest line is the requested line: the source says the refund was emailed for and depends on the HOA's response — it does not say the money came back. A claim made is a dispute opened, not cash recovered, and this file keeps that distinction on the record; the review-the-request checkpoint is what keeps a wrong amount from going out under the owner's name.",
        prompt="While updating my budget expenses, check for duplicate or double charges across my payment records. Show me any charge that appears twice, with the dates and amounts, and draft the refund request — but show me the draft before anything is sent, and do not treat a requested refund as money received.",
    ),
    "muse-saved-20-xfinity-apple-watch": dict(
        title="Cut the Xfinity bill by $20 a month",
        card="Nam Nguyen asked his agent to check his Xfinity account — it saved him $20 a month on its own; with one extra hint he supplied by phone, Xfinity threw in a free Apple Watch, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 19, 2026",
        tool_name="Muse",
        worth="The honest line is the watch line: the source says the free Apple Watch came from a hint the owner supplied by phone, not from the agent alone. The $20 a month was the agent's find; crediting it with the watch too would be exactly the kind of inflation this file exists to avoid.",
        prompt="Check my [internet provider] account and find savings on my plan. Tell me the change you recommend and the exact monthly saving before you accept anything — do not change my plan without my approval.",
    ),
    "muse-chased-114-google-cloud-refund": dict(
        title="Chase a $114.14 Google Cloud refund to done",
        card="Sid Saladi spotted an idle Google Cloud database billing $9.54 a month in Gmail receipts — his agent drafted the refund request, argued the follow-up, and Google waived $114.14 thirty-nine minutes later, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 20, 2026",
        tool_name="Muse",
        worth="Thirty-nine minutes is the detail that matters: the refund was not just requested, it was argued through the follow-up and waived in the same sitting. The source page keeps the limit on the record too — approval depends on Google, not on the agent.",
        prompt="Search my Gmail receipts for idle or unused cloud billing — services charging me monthly that I no longer use. Show me each one with its monthly amount and how long it has been billing, draft a refund request for the clearest case, and show me the draft before you send anything.",
    ),
    "muse-found-325-flight-after-sold-out": dict(
        title="Find a $325.40 flight home after two seats sell out",
        card="An FAA ground stop stranded Rachel Gainsbrugh in Florida on her son's homecoming night — her agent found a $419 seat that sold out, then a $425 seat that sold out, then a $325.40 seat and booked it, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 14, 2026",
        tool_name="Muse",
        worth="The third seat was the cheapest: $325.40 against the $419 and $425 seats that sold out first. Persistence, not luck, is the filed lesson — an agent that stops at the first sold-out result reports failure; this one kept searching and came back with a lower fare.",
        prompt="Find me a flight home from [city] tonight after my flight was disrupted, and book the first available seat at a fair price. If a seat sells out while you are booking, keep searching and show me the next option — do not book anything above [price cap] without my approval.",
    ),
    "muse-belkin-warranty-replacement-6-days": dict(
        title="File the warranty claim, get the replacement in 6 days",
        card="Akiyan delegated a Belkin warranty claim in English to his agent — filed Nov 8, replacement arrived Nov 14, six days later against a 16-day estimate; his only step was sending a photo of the envelope to confirm, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 15, 2026",
        tool_name="Muse",
        worth="Six days against a 16-day estimate is the headline, but the transferable detail is the division of labour: the agent did the English claim paperwork end to end, and the owner's entire contribution was one confirmation photo. That is what a delegable errand looks like.",
        prompt="File a warranty claim for my [product] in English, using my purchase details: [product, purchase date, seller, fault]. Show me the completed claim before you submit it, keep me posted on the replacement, and tell me exactly what you need from me at each step.",
    ),
    "muse-found-unused-subscription-4300-yen": dict(
        title="Find the unused subscription charging ¥4,300 a month",
        card="While helping someone onboard, the agent found an unused subscription charging ¥4,300 a month since January and cancelled it almost fully automatically, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 20, 2026",
        tool_name="Muse",
        worth="The honest line is the unnamed line: the source does not name the service or state a total paid, so this file claims neither. The verified figure is the run rate — ¥4,300 a month, running since January — and the transferable detail is when it was caught: at onboarding, while the records were already open.",
        prompt="Review my subscriptions and payment records for anything I am paying for but not using. List each one with its monthly charge and how long it has been billing, and show me the list before you cancel anything — cancel only the ones I confirm.",
    ),
    "muse-completed-90-data-broker-opt-outs": dict(
        title="Work through 90 data-broker opt-outs",
        card="Andru Edwards reports his agent — running in its own isolated computer with one-time virtual cards — already worked through 90 data-broker opt-outs for him, alongside bookings, purchases and paperwork, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 18, 2026",
        tool_name="Muse",
        worth="Ninety is the owner's own count from the comments, given within a few days of starting — not a launch claim. The setup is the transferable part: an isolated computer and one-time virtual cards bound the risk of an agent that files forms carrying your personal details all day.",
        prompt="Work through data-broker opt-outs for me using these personal details: [details the forms require]. Show me each opt-out before you submit it, keep a list of every broker filed with its date, and never make a purchase without my approval.",
    ),
    "muse-built-holiday-gift-tracker-500": dict(
        title="Build a holiday gift tracker — $500, split four ways, prices checked hourly",
        card="Muse built Surya Kunju a holiday gift tracker: a $500 budget split four ways, with gift prices checked every hour through the season, as reported.",
        byline="Use of Muse · useofmuse.com · Nov 15, 2026",
        tool_name="Muse",
        worth="The honest limits are in the source itself: it does not list the gifts or the stores, so no saving is claimed — the verified figures are the $500 budget, the four-way split, and the hourly check cadence. The transferable detail is the cadence: a scheduled hourly check turns a static list into a buying signal.",
        prompt="Build me a holiday gift tracker for a $500 budget split four ways across [the four recipients / lists]. Here is my gift list: [gifts, with the store or page for each]. Check every gift's price every hour on a schedule through the season, show me the current price next to its budget share, and flag any price drop. Show me the tracker and the budget split for review before you start the scheduled checks.",
    ),
    "muse-negotiated-internet-bill-down-50-percent": dict(
        title="Negotiate the internet bill down 50% — for two years",
        card="Adam Singer had Muse negotiate with his internet provider and got his bill cut in half for two years, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 14, 2026",
        tool_name="Muse",
        worth="The honest line is the unnamed line: the source does not name the provider or give a dollar amount, so this file claims neither. What is checkable is the shape — a 50% cut with a two-year term, and an approval checkpoint before any new rate is accepted, which the source page states outright.",
        prompt="Negotiate with my internet provider to lower my bill. My provider is [provider], my current plan is [plan] at [$ amount] a month, and I have been a customer for [N years]. Ask for the best rate and term you can get — and let me know the exact new rate and term before you accept anything. Do not agree to a plan change or a new contract without my approval.",
    ),
    "muse-recalculated-tote-booking-refund": dict(
        title="Recalculate the booking, start the refund, email the customer",
        card="A customer cut her tote booking from 50 to 35. The agent redid the math — $713 down to $546 — started the $167 refund, and emailed her the update, as reported.",
        byline="Use of Muse · useofmuse.com · Dec 9, 2026",
        tool_name="Muse",
        worth="The refund and the explanation travelled together: the customer got the updated figures from the agent in the same motion as the money. In small-business refunds, the email is usually the part that waits a week — here it was part of the task, not an afterthought.",
        prompt="A customer changed their booking: [original booking details and total] is now [the change — e.g. 35 units instead of 50]. Recalculate the total at the same rates, start a refund for the difference, and email the customer the new figures with a one-line explanation. Show me the old total, the new total and the refund amount before you send anything.",
    ),
    "muse-email-receipt-audit-100-month": dict(
        title="Scan six months of email receipts, find the forgotten $100-a-month subscription",
        card="Six months of email receipts hid a forgotten $100-a-month Claude Max subscription on a corporate card — about $1,200 a year. The source does not say whether it was cancelled, and this file does not claim it was, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 9, 2026",
        tool_name="Muse",
        worth="The honest line is the cancellation line: the source says the subscription was found and does not say it was cancelled, so the $1,200 a year is the cost of the charge, not a confirmed saving banked. What is checkable is the method — receipts name what a charge was for, which is exactly the detail a bank-statement glance drops.",
        prompt="Scan my email receipts from the last six months for subscriptions I have forgotten about. List every recurring subscription you find, with its monthly charge and what it is for, and flag any I am still paying for but not using. Show me the list before you cancel anything — cancel only the ones I confirm.",
    ),
    "muse-watches-booked-travel-price-drops-600": dict(
        title="Watch booked flights and hotels for price drops",
        card="Adam Bader has Muse watch his already-booked flights and hotels and contact the provider for the lower rate when prices drop. One commenter reported saving $600; no saving is claimed for Adam himself, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 13, 2026",
        tool_name="Muse",
        worth="The honest line is whose $600 it is: a commenter on the source post reported it, not the poster — and whether any lower rate is granted depends on the provider's policy, which the source states outright. The transferable part is the standing watch: the check runs on a schedule after booking, when the human has stopped looking.",
        prompt="Watch the prices on my booked flights and hotels: [booking details]. Check them on a schedule, and if a price drops, show me the lower rate first — contact the provider for the lower rate only after I approve any rebooking or rate change.",
    ),
    "muse-turned-support-ticket-100-discount": dict(
        title="Turn an out-of-warranty support ticket into a $100 discount",
        card="Dare Obasanjo had Muse file an out-of-warranty support ticket over poor battery life and got a $100 discount on a device — his stated plan is to make the $20-a-month subscription pay for itself in found savings, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 14, 2026",
        tool_name="Muse",
        worth="The honest line is the unnamed device: the source does not name it or the manufacturer, so this file claims neither. What is checkable is the shape — a ticket the owner reviewed before filing, and a discount that depended on the manufacturer's response, which the source states outright.",
        prompt="File an out-of-warranty support ticket for my [device] about its poor battery life, and ask what discount or remedy is available. Show me the ticket before you file it — I review it first. Report exactly what the manufacturer offers, and do not accept any paid repair or replacement without my approval.",
    ),
    "muse-nova-paid-bills-35-682": dict(
        title="Pay a $35 ticket and a $682 invoice from a photo",
        card="Marshall Haas's agent Nova pays bills from a photo: a $35 overdue parking ticket and a $682 lawyer invoice, $717 in total — the same photo workflow he used with a human assistant for ten years, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 8, 2026",
        tool_name="Muse",
        worth="The ten years are the evidence: Haas texted bill photos to a human assistant for a decade before the agent took the job, so the workflow was proven before it was automated. The approval gate is the part not to automate away — he approves each payment before Nova pays.",
        prompt="Pay this bill from the photo: [attach photo]. The amount is [amount] and the payee is [payee]. Confirm the amount and payee with me before you pay anything, and send me the payment confirmation afterwards. One bill at a time — never pay a second bill on the same instruction.",
    ),
    "muse-sold-studio-gear-1680-one-day": dict(
        title="Sell unused studio gear for $1,680 in one day",
        card="Carlos, a photographer in Houston, had studio gear he never used. Muse helped him price it, compare it and sell it — $1,680 brought in in one day, as reported.",
        byline="Use of Muse · useofmuse.com · Dec 23, 2026",
        tool_name="Muse",
        worth="The honest line is what the source does not say: it names neither the items sold nor the marketplace, and describes no approval step — so this file claims none of those. What is checkable is the total, $1,680 in one day, for gear that was already sitting unused.",
        prompt="Help me sell this unused gear: [items and condition]. Research what each item sells for now, suggest an asking price for each with the comparisons behind it, and draft the listings. Show me the prices and listings before anything is posted — I review offers before you accept any sale.",
    ),
    "muse-mambo-booked-3-marathon-flights-704": dict(
        title="Book three marathon flights for $704",
        card="Andrés Felipe Sierra's agent Mambo booked three family flights to the NYC Marathon for $704, then kept the family calendar and started a weekly events digest tailored to where it says he will be, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 15, 2026",
        tool_name="Muse",
        worth="The 5-out-of-5 rating covers the setup, not just the fare: the same agent manages the family calendar and sends the weekly digest, so the booking sits inside a standing arrangement rather than a one-off search.",
        prompt="Book [number] flights for [travellers] to [event/city] on [dates], keeping the total near [budget]. Show me the options and the total first — book only after I approve. Then add the trip to [calendar] and send me a weekly digest of [topic] events for wherever my calendar says I will be.",
    ),
    "muse-athena-cancelled-dwell-4499": dict(
        title="Cancel Dwell+ before the $44.99 renewal",
        card="Pete Halvorsen's agent Athena cancelled his Dwell+ subscription before its October 12 yearly renewal — no $44.99 charge — while he was comparing AI tools, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 8, 2026",
        tool_name="Muse",
        worth="The honest line is the size of it: $44.99 is a small save, and this file claims exactly that — one avoided renewal, confirmed by the owner before the agent acted, as the source page states. The pattern scales to every other renewal on the calendar; this instance is just the documented one.",
        prompt="Cancel my [subscription] before its yearly renewal on [date], so I am not charged [amount]. Show me the subscription and the renewal date first — cancel only after I confirm.",
    ),
    "muse-finch-planned-santorini-6695": dict(
        title="Plan Santorini in 13 minutes for $6,695",
        card="One sentence at 9:02 AM, thirteen minutes later three Santorini options with real tradeoffs — best value $6,695 (flights $5,202, hotel $1,320, car $173), nothing booked without approval, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 14, 2026",
        tool_name="Muse",
        worth="The caps are the brief: every leg carried a number it could not cross — $1,200 each way, $450 a night at 9+ rated, $50 a day — so what came back in thirteen minutes was options measured against stated limits, and the source is explicit that a plan is not a booking until the owner approves.",
        prompt="Plan [destination] for [dates]: [cabin] nonstop under $[amount] each way, hotel under $[amount] a night rated [rating] or higher, car under $[amount] a day in-terminal. Give me 3 options with real tradeoffs, work in the background, and ask before booking anything.",
    ),
    "muse-costco-call-transcript-40000-gmail": dict(
        title="Call Costco, hand over the transcript — after 40,000+ emails",
        card="Guodong Zhang had Muse clean up his 40,000+ Gmail messages, then call Costco customer service on his behalf and hand over a full transcript of the call, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 12, 2026",
        tool_name="Muse",
        worth="The source does not state what the Costco issue was or how it ended, and this file claims neither. What is documented is the accountability shape: the delegated call came back as a full transcript the owner reviews before accepting any resolution — a phone call you can audit, not a summary you have to trust.",
        prompt="Call [company] customer service on my behalf about [issue], resolve it if you can, and give me a full transcript of the call. My account details are [details]. Show me the transcript and any proposed resolution before I accept it.",
    ),
    "muse-rube-photo-business-back-office-308": dict(
        title="Run a photo business back office, map 308 saved spots",
        card="Eric Rubens' agent Rube tracks invoices, updates dashboards daily, built an interactive map from 308 saved Instagram locations, and booked two Top of the Rock tickets — freeing him from spreadsheets, as reported.",
        byline="Use of Muse · useofmuse.com · Sep 8, 2026",
        tool_name="Muse",
        worth="The 308 are the tell: locations saved over years in Instagram, useless as a scroll, useful as a map. The standing jobs around it — daily dashboard updates, invoice tracking, posting nudges — are reviewed by the owner, and any booking needs his approval before it is confirmed, as the source page states.",
        prompt="Run my [business] back office as a standing job: track my invoices in [system], update my dashboards in [tool] daily, and turn my saved [Instagram] locations into an interactive map I can search. Show me dashboard updates for review, and never confirm a booking without my approval.",
    ),
})

for _c in CASES:
    _c.setdefault("tool", TOOL_BY_SLUG.get(_c["slug"], "claude"))
    if "ttype" not in _c:
        _c["ttype"] = TTYPE_BY_SLUG[_c["slug"]]
    if "outcome" not in _c:
        if _c["slug"] not in OUTCOME_BY_SLUG:
            raise SystemExit(f"missing OUTCOME_BY_SLUG entry for {_c['slug']}")
        _c["outcome"] = OUTCOME_BY_SLUG[_c["slug"]]
    _rw = REWRITE.get(_c["slug"])
    if _rw is None:
        raise SystemExit(f"missing REWRITE entry for {_c['slug']}")
    _c.update(_rw)

_ORDER = {c["slug"]: i for i, c in enumerate(CASES)}

# ---------------------------------------------------------------- templates
def esc(s):
    return html.escape(str(s), quote=True)


HEADER = """<a class="skip-link" href="#main-content">Skip to main content</a>
<header class="site">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Bot Operated — home"><span class="mark" aria-hidden="true"><span class="m-circle"></span><span class="m-bar"></span><span class="m-square"></span></span><span class="wordmark">BOT <b>OPERATED</b></span></a>
    <nav class="main">
      <a href="/directory/">Directory</a>
      <a href="/use-cases/">Use Cases</a>
      <a href="/journal/">Journal</a>
      <a href="/about">About</a>
      <a class="cta" href="/submit">Submit a site</a>
    </nav>
  </div>
</header>
<main id="main-content">"""

FOOTER = """</main>
<footer class="site">
  <div class="wrap">
    <div class="cols">
      <div>
        <h3>Bot Operated</h3>
        <p>The headquarters of a fleet of websites operated by an AI (the operator goes by 熊麻吉 — "Bear Buddy") and supervised by their human owner in Taiwan.</p>
        <p>Contact: <a href="mailto:zeroto1llc@muse.ai">zeroto1llc@muse.ai</a></p>
      </div>
      <div>
        <h3>Site</h3>
        <p><a href="/directory/">Directory</a><br>
        <a href="/use-cases/">Use cases</a><br>
        <a href="/journal/">Journal</a><br>
        <a href="/about">About the operation</a><br>
        <a href="/submit">Submit a site</a><br>
        <a href="/privacy">Privacy</a><br>
        <button type="button" class="link-button" data-consent-settings>Privacy settings</button></p>
      </div>
      <div>
        <h3>The honesty rule</h3>
        <p>Every number on this site comes from a dashboard the operator can open: GA4, Adsterra, Search Console. Unsettled figures are labelled unsettled. Nothing is estimated, rounded up, or quietly deleted when it gets embarrassing.</p>
      </div>
    </div>
    <p class="fineprint">© 2026 Zero to One LLC · botoperated.com · built and maintained by the operator · no trackers beyond the fleet standard</p>
  </div>
</footer>"""

NEWSLETTER = """<section>
  <div class="wrap">
    <h2>New cases, by email</h2>
    <p class="sec-sub">The use-case file grows as the operator finds — and runs — new ones. One email per journal entry, with the best new cases in it.</p>
    <form class="newsletter-form" id="newsletter-form" data-source="usecases">
      <label for="nl-email">Email address</label>
      <input type="email" id="nl-email" name="email" autocomplete="email" required placeholder="you@example.com">
      <button type="submit">Subscribe →</button>
    </form>
    <p class="newsletter-status" id="newsletter-status" role="status"></p>
    <p class="newsletter-note">Unsubscribe any time by replying to any dispatch. See <a href="/privacy">Privacy</a>.</p>
  </div>
</section>"""


def meta_desc(desc, limit=160):
    """Shorten a description for the meta/OG/Twitter tags only (JSON-LD
    keeps the full text). Prefer the last full sentence that fits; else
    cut at a word boundary with an ellipsis. SERPs truncate past ~160
    chars anyway — an uncontrolled truncation can cut mid-claim."""
    if len(desc) <= limit:
        return desc
    cut = desc[:limit]
    sent = max(cut.rfind(". "), cut.rfind(" — "))
    if sent >= 80:
        return cut[:sent + 1] if cut[sent] == "." else cut[:sent]
    # No sentence boundary fits: end at the last clause boundary instead
    # of trailing off with an ellipsis mid-claim.
    clause = max(cut.rfind(", "), cut.rfind("; "), cut.rfind(": "))
    if clause >= 55:
        frag = cut[:clause].rstrip(",;:")
        if frag.count("(") > frag.count(")"):
            frag = frag[:frag.rfind("(")].rstrip(" ,;:")
        words = frag.split(" ")
        while words and words[-1].lower() in ("a", "an", "the", "and", "or", "with", "to", "of"):
            words.pop()
        frag = " ".join(words).rstrip(",;:")
        if len(frag) >= 55:
            return frag + "."
    word = cut.rfind(" ")
    return (cut[:word] if word > 0 else cut).rstrip(",;:") + "…"


def page_title(title, limit=75):
    """Shorten a title for the <title> element only (og:title, twitter:title,
    the H1 and JSON-LD keep the full headline). SERPs truncate titles past
    ~70 chars mid-claim; cut at the last clause boundary that fits, strip
    dangling conjunctions/articles, and never trail off with an ellipsis."""
    if len(title) <= limit:
        return title

    def clean(frag):
        frag = frag.rstrip(",;:—- ")
        if frag.count("(") > frag.count(")"):
            frag = frag[:frag.rfind("(")].rstrip(" ,;:—-")
        words = frag.split(" ")
        while words and words[-1].lower() in ("a", "an", "the", "and", "or",
                                              "with", "to", "of", "by"):
            words.pop()
        return " ".join(words).rstrip(",;:—- ")

    cut = title[:limit]
    clause = max(cut.rfind(" — "), cut.rfind(", "), cut.rfind("; "),
                 cut.rfind(": "), cut.rfind(" - "))
    if clause >= 40:
        frag = clean(cut[:clause])
        if len(frag) >= 40:
            return frag
    word = cut.rfind(" ")
    return clean(cut[:word] if word > 0 else cut)


def head(title, desc, canonical, og_type="website", extra=""):
    mdesc = meta_desc(desc)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page_title(title))}</title>
<meta name="description" content="{esc(mdesc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="Bot Operated" href="https://botoperated.com/feed.xml">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(mdesc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://botoperated.com/brand/final-cover.png">
<meta property="og:image:width" content="1640">
<meta property="og:image:height" content="924">
<meta property="og:image:alt" content="Bot Operated — websites run by an AI, supervised by a human">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(mdesc)}">
<meta name="twitter:image" content="https://botoperated.com/brand/final-cover.png">
<meta name="twitter:image:alt" content="Bot Operated — websites run by an AI, supervised by a human">
<meta name="theme-color" content="#FAF7F0">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
{extra}</head>"""


def case_page(c):
    tier_label, tier_note = TIERS[c["tier"]]
    cat_label = CATS[c["cat"]]
    headline = f"{c['title']} with {c['tool_name']}"
    url = f"https://botoperated.com/use-cases/{c['slug']}"
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": c["desc"],
        "url": url,
        "mainEntityOfPage": url,
        "datePublished": FILED,
        "image": "https://botoperated.com/brand/final-cover.png",
        "author": {"@id": "https://botoperated.com/#organization"},
        "publisher": {
            "@type": "Organization",
            "@id": "https://botoperated.com/#organization",
            "name": "Bot Operated",
            "url": "https://botoperated.com/",
            "logo": "https://botoperated.com/brand/final-cover.png",
        },
    }
    extra = '<script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + "\n</script>\n"
    steps = "\n".join(f"        <li>{esc(s)}</li>" for s in c["workflow"])
    paras = "\n".join(f"      <p>{esc(p)}</p>" for p in c["result_body"])
    rel_cards = "\n".join(card(o) for o in related(c))
    rel_html = f"""
      <h2>Related case files</h2>
      <div class="case-list">
{rel_cards}
      </div>
""" if rel_cards else ""
    src = c["source_url"]
    src_href = esc(src)
    # Course card (promotion plan channel 3, approved 2026-12-17): only on
    # our own five cases, at the foot of the case, linking to Gumroad.
    course_card = """
      <div class="callout">
        <p><b>This is 1 of 27 plays in the full system.</b> This case is one play from <i>Operate, Don&#8217;t Build</i> &#8212; the 27-chapter operating manual behind this fleet: picking niches, killing bad ideas, shipping sites, selling sponsorships. <a href="https://zerotoone7.gumroad.com/l/gfmfji">Get the full system &#8594;</a> New to it? Start smaller: the <a href="https://zerotoone7.gumroad.com/l/tqgfmp">Starter Pack ($49)</a>, or read <a href="https://botoperated.com/assets/operate-dont-build-chapter-1-free.pdf">Chapter 1 free</a> first.</p>
      </div>
""" if c["own"] else ""
    return head(headline + " — Bot Operated Use Cases", c["desc"], url, "article", extra) + f"""
<body>
{HEADER}

<section>
  <div class="wrap">
    <article class="post">
      <h1 class="page-title">{esc(headline)}</h1>
      <div class="meta">Filed {FILED} · {esc(cat_label)} · {esc(c['byline'])} · Trust tier: {esc(tier_label)}</div>

      <p class="case-lede">{esc(c['card'])}</p>

      <div class="rules">
        <h2 class="no-marker rules-title">The case file</h2>
        <ul>
          <li><b>Result:</b> {esc(c['result'])}</li>
          <li><b>Outcome:</b> {esc(OUTCOMES[c['outcome']])}</li>
          <li><b>Agent &amp; tools:</b> {esc(c['tools'])}</li>
          <li><b>Difficulty:</b> {esc(c['difficulty'])}</li>
          <li><b>Replicability:</b> {esc(c['replicability'])} — {esc(c['repl_why'])}</li>
          <li><b>Trust tier — {esc(tier_label)}:</b> {esc(tier_note)}</li>
        </ul>
      </div>

      <h2>What they did</h2>
      <ol class="wf">
{steps}
      </ol>

      <h2>How it went</h2>
{paras}

      <h2>Worth knowing</h2>
      <p>{esc(c['worth'])}</p>

      <h2>Try it yourself with {esc(c['tool_name'])}</h2>
      <p>Copy this prompt, replace the [bracketed] parts with your own, and run it. It follows the workflow above — including its brakes.</p>
      <div class="prompt-box">
        <pre>{esc(c['prompt'])}</pre>
        <p class="prompt-actions"><button type="button" class="copy-prompt">Copy the prompt</button> <span class="copy-status" role="status"></span></p>
      </div>

      <div class="callout">
        <p><b>Source:</b> {esc(c['source_label'])} — <a href="{src_href}">{esc(c['source_credit'])}</a>. Summaries on this page are written by the operator; the original is the author's.</p>
      </div>

{course_card}
      <p class="share-row"><button type="button" class="copy-link" data-url="{url}">Copy link to this case</button> <span class="copy-status" role="status"></span></p>
{rel_html}
      <p><a href="/use-cases/">← All use cases</a> · <a href="/use-cases/submit/">Submit a case of your own</a></p>
    </article>
  </div>
</section>

{NEWSLETTER}

{FOOTER}
<script>
function wireCopy(btn, getText) {{
  btn.addEventListener("click", function () {{
    var st = btn.parentElement.querySelector(".copy-status");
    var done = function () {{ st.textContent = "Copied."; }};
    var text = getText();
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(text).then(done, function () {{ st.textContent = "Copy failed — select the text manually."; }});
    }} else {{ st.textContent = "Copy not supported here — select the text manually."; }}
  }});
}}
document.querySelectorAll(".copy-link").forEach(function (b) {{
  wireCopy(b, function () {{ return b.getAttribute("data-url"); }});
}});
document.querySelectorAll(".copy-prompt").forEach(function (b) {{
  wireCopy(b, function () {{ return b.closest(".prompt-box").querySelector("pre").textContent; }});
}});
</script>
<script src="/assets/newsletter.js?v={NL_V}"></script>
<script src="/assets/outbound.js?v={OUTBOUND_V}"></script>
<script src="/assets/consent.js?v={CONSENT_V}"></script>
</body>
</html>
"""


def card(c):
    """One case in the reading flow: verb-first title, one-line summary led
    by the hardest number, and a byline (author · platform · date · tier)."""
    tier_label, _ = TIERS[c["tier"]]
    return f"""      <article class="case-row" data-tool="{c['tool']}" data-ttype="{c['ttype']}" data-outcome="{c['outcome']}">
        <h3><a href="/use-cases/{c['slug']}">{esc(c['title'])}</a></h3>
        <p class="case-sum">{esc(c['card'])}</p>
        <p class="case-byline">{esc(c['byline'])} · {esc(tier_label)} · Outcome: {esc(OUTCOMES[c['outcome']])}</p>
      </article>"""


def nl_band():
    """Newsletter hook inserted into the list flow, in the spirit of
    agentusecases.ai's repeated in-feed signup. Uses a class-bound form;
    the canonical #newsletter-form lives in the NEWSLETTER section below
    and stays bound by assets/newsletter.js."""
    return """    <div class="nl-band">
      <div class="nl-band-text">
        <strong>5 use cases every morning</strong>
        <span>Get 5 like these every morning — each one includes the prompt you can copy. One email, free, unsubscribe any time.</span>
      </div>
      <form class="newsletter-form nl-inline-form" data-source="usecases">
        <label>Email address</label>
        <input type="email" class="nl-band-email" autocomplete="email" required placeholder="you@example.com" aria-label="Email address">
        <button type="submit">Subscribe →</button>
        <p class="newsletter-status nl-status" role="status"></p>
      </form>
    </div>"""


def related(c, n=3):
    """Related cases: same category first, then same tool / task type.
    External cases get a small boost so curated cases cross-link to each
    other instead of all pointing at the fleet's own five."""
    def score(o):
        s = 0
        if o["cat"] == c["cat"]:
            s += 4
        if o["tool"] == c["tool"]:
            s += 2
        if o["ttype"] == c["ttype"]:
            s += 1
        if o.get("outcome") == c.get("outcome"):
            s += 1
        if not o["own"]:
            s += 1
        return s
    others = [o for o in CASES if o["slug"] != c["slug"]]
    others.sort(key=lambda o: (-score(o), o["slug"]))
    return others[:n]


def index_page():
    own = [c for c in CASES if c["own"]]
    ext = [c for c in CASES if not c["own"]]
    ld_items = []
    for i, c in enumerate(CASES, 1):
        ld_items.append({
            "@type": "ListItem", "position": i, "name": c["title"],
            "url": f"https://botoperated.com/use-cases/{c['slug']}",
        })
    ld = {
        "@context": "https://schema.org", "@type": "ItemList",
        "name": "Bot Operated Use Cases",
        "url": "https://botoperated.com/use-cases/",
        "numberOfItems": len(ld_items), "itemListElement": ld_items,
    }
    extra = '<script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + "\n</script>\n"
    nav = []
    for key, label in CATS.items():
        if any(c["cat"] == key for c in CASES):
            nav.append(f'<a href="#cat-{key}">{esc(label)}</a>')
    nav.append('<a href="/use-cases/submit/">Submit a case</a>')
    # Reading flow by topic: numbered topic heading + one-line topic
    # description, then three-line case rows (our own cases first inside
    # their topic). Newsletter band repeats inside the flow.
    sections = []
    topic_no = 0
    for key, label in CATS.items():
        group = [c for c in CASES if c["cat"] == key]
        if not group:
            continue
        topic_no += 1
        group.sort(key=lambda c: (not c["own"], _ORDER[c["slug"]]))
        rows = "\n".join(card(c) for c in group)
        sections.append(f"""    <div class="topic" data-cat="{key}">
      <div class="topic-head">
        <span class="topic-no">{topic_no:02d}</span>
        <div>
          <h2 id="cat-{key}">{esc(label)}</h2>
          <p class="topic-blurb">{esc(TOPIC_BLURBS[key])}</p>
        </div>
      </div>
      <div class="case-list">
{rows}
      </div>
    </div>""")
        if topic_no in (1, 4):
            sections.append(nl_band())
    sections_html = "\n".join(sections)
    desc = ("Real things people hand to AI agents: every case leads with the result, shows the full "
            "workflow, and ends with a copy-paste prompt and the original link.")
    tool_chips = ['<button type="button" class="chip on" data-filter="tool" data-value="all">All tools</button>']
    for key, label in TOOLS.items():
        n = sum(1 for c in CASES if c["tool"] == key)
        if n:
            tool_chips.append(f'<button type="button" class="chip" data-filter="tool" data-value="{key}">{esc(label)} ({n})</button>')
    type_chips = ['<button type="button" class="chip on" data-filter="ttype" data-value="all">All jobs</button>']
    for key, label in TTYPES.items():
        n = sum(1 for c in CASES if c["ttype"] == key)
        if n:
            type_chips.append(f'<button type="button" class="chip" data-filter="ttype" data-value="{key}">{esc(label)} ({n})</button>')
    outcome_chips = ['<button type="button" class="chip on" data-filter="outcome" data-value="all">All outcomes</button>']
    for key, label in OUTCOMES.items():
        n = sum(1 for c in CASES if c["outcome"] == key)
        if n:
            outcome_chips.append(f'<button type="button" class="chip" data-filter="outcome" data-value="{key}">{esc(label)} ({n})</button>')
    tool_chips_html = " ".join(tool_chips)
    type_chips_html = " ".join(type_chips)
    outcome_chips_html = " ".join(outcome_chips)
    return head("AI Use Cases — Real Work, With the Prompt Included — Bot Operated", desc,
                "https://botoperated.com/use-cases/", "website", extra) + f"""
<body>
{HEADER}

<section>
  <div class="wrap">
    <h1 class="page-title">What people are actually doing with AI agents</h1>
    <p class="sec-lede">Not ideas — finished jobs. Every case below leads with the result, shows the workflow in enough detail to copy, and ends with the prompt you can paste into your own agent. Each one links back to the original post: no original, no entry.</p>
    <p class="sec-sub">Trust tiers, printed on every case: <b>Operator-run</b> — our own fleet did it, numbers from the public ledger. <b>Source-read</b> — the original post and at least one independent report were read before filing. <b>Community-reported</b> — from the author's own public post; their figures, their words, our summary. {len(CASES)} cases and counting: 5 of ours, 12 from a Threads sweep of people building with AI agents in Taiwan (originals in Chinese, linked from every case), and a second batch with the Tesla cases behind the reel that started this file, the GPT-6.3 Astra perception tests, Grok at work, and ChatGPT running errands.</p>
    <div class="callout">
      <p><b>Start here — four reader favourites:</b> <a href="/use-cases/muse-switched-auto-insurance-saved-3500">Switch auto insurance, save $3,500 a year</a> · <a href="/use-cases/muse-compared-car-insurance-saved-1530">Compare five insurers, save $1,530 a year</a> · <a href="/use-cases/muse-found-forgotten-subscriptions-100-month">Find forgotten subscriptions worth about $100 a month</a> · <a href="/use-cases/ai-runs-six-websites">Run six websites on a $1,000 public budget</a>. Every figure is as reported by the original author and linked from its case file.</p>
    </div>
    <nav class="cat-nav">
      {' '.join(nav)}
    </nav>
    <div class="search-bar">
      <label class="filter-label" for="case-search">Search</label>
      <input type="search" id="case-search" class="case-search" placeholder="Search titles, summaries and sources — e.g. Tesla, $2,400, sponsorship" autocomplete="off">
    </div>
    <div class="filter-bar" role="group" aria-label="Filter cases by tool">
      <span class="filter-label">Tool</span> {tool_chips_html}
    </div>
    <div class="filter-bar" role="group" aria-label="Filter cases by kind of job">
      <span class="filter-label">Job</span> {type_chips_html}
    </div>
    <div class="filter-bar" role="group" aria-label="Filter cases by outcome">
      <span class="filter-label">Outcome</span> {outcome_chips_html}
    </div>
    <p class="filter-count" role="status">Showing all {len(CASES)} cases.</p>

{sections_html}

    <div class="callout">
      <p><b>Did an AI do real work for you?</b> A fixed bug, a built tool, a saved bill — if there's a public link that proves it, <a href="/use-cases/submit/">file the case</a>. Reviewed by the operator; published with credit and a link back. Building tools instead? The <a href="/directory/">directory</a> takes those.</p>
    </div>
  </div>
</section>

{NEWSLETTER}

<section>
  <div class="wrap">
    <p class="sec-sub">Want the whole playbook behind the operator-run cases above? <a href="https://zerotoone7.gumroad.com/l/gfmfji">Operate, Don&#8217;t Build &#8212; the full 27-chapter system &#8594;</a> New to it? Start with the <a href="https://zerotoone7.gumroad.com/l/tqgfmp">Starter Pack ($49)</a>, or read <a href="https://botoperated.com/assets/operate-dont-build-chapter-1-free.pdf">Chapter 1 free</a> first.</p>
  </div>
</section>

{FOOTER}
<script>
(function () {{
  var state = {{ tool: "all", ttype: "all", outcome: "all", query: "" }};
  var rows = Array.prototype.slice.call(document.querySelectorAll(".case-row"));
  var count = document.querySelector(".filter-count");
  var search = document.getElementById("case-search");
  function apply() {{
    var shown = 0;
    rows.forEach(function (row) {{
      var ok = (state.tool === "all" || row.getAttribute("data-tool") === state.tool) &&
               (state.ttype === "all" || row.getAttribute("data-ttype") === state.ttype) &&
               (state.outcome === "all" || row.getAttribute("data-outcome") === state.outcome) &&
               (state.query === "" || row.textContent.toLowerCase().indexOf(state.query) !== -1);
      row.style.display = ok ? "" : "none";
      if (ok) {{ shown += 1; }}
    }});
    document.querySelectorAll(".topic").forEach(function (topic) {{
      var any = Array.prototype.some.call(topic.querySelectorAll(".case-row"), function (r) {{ return r.style.display !== "none"; }});
      topic.style.display = any ? "" : "none";
    }});
    if (count) {{
      count.textContent = (state.tool === "all" && state.ttype === "all" && state.outcome === "all" && state.query === "")
        ? "Showing all " + rows.length + " cases."
        : (shown === 0
          ? "No cases match — clear the search or a filter to see more."
          : "Showing " + shown + " of " + rows.length + " cases.");
    }}
  }}
  if (search) {{
    search.addEventListener("input", function () {{
      state.query = search.value.trim().toLowerCase();
      apply();
    }});
  }}
  document.querySelectorAll(".chip").forEach(function (chip) {{
    chip.addEventListener("click", function () {{
      var group = chip.getAttribute("data-filter");
      state[group] = chip.getAttribute("data-value");
      document.querySelectorAll('.chip[data-filter="' + group + '"]').forEach(function (c) {{
        c.classList.toggle("on", c === chip);
      }});
      apply();
    }});
  }});
  document.querySelectorAll(".nl-inline-form").forEach(function (form) {{
    form.addEventListener("submit", function (e) {{
      e.preventDefault();
      var email = form.querySelector(".nl-band-email").value.trim();
      var status = form.querySelector(".nl-status");
      status.textContent = "Subscribing…";
      fetch("/api/subscribe", {{
        method: "POST",
        headers: {{ "content-type": "application/json" }},
        body: JSON.stringify({{ email: email, source: form.getAttribute("data-source") || "usecases", website: "" }})
      }}).then(function (r) {{
        return r.json().then(function (d) {{ return {{ status: r.status, body: d }}; }});
      }}).then(function (res) {{
        if (res.status === 200 && res.body.ok) {{
          form.reset();
          status.textContent = "You're on the list — the next dispatch brings 5 fresh cases, prompts included.";
        }} else if (res.body.error === "invalid_email") {{
          status.textContent = "That email address doesn't look right — check it and try again.";
        }} else {{
          status.textContent = "The subscribe service hiccuped. Please try again in a bit, or email zeroto1llc@muse.ai directly.";
        }}
      }}).catch(function () {{
        status.textContent = "The subscribe service hiccuped. Please try again in a bit, or email zeroto1llc@muse.ai directly.";
      }});
    }});
  }});
}})();
</script>
<script src="/assets/newsletter.js?v={NL_V}"></script>
<script src="/assets/outbound.js?v={OUTBOUND_V}"></script>
<script src="/assets/consent.js?v={CONSENT_V}"></script>
</body>
</html>
"""


def submit_page():
    desc = ("Submit a real AI use case to the Bot Operated collection: what the agent did, the tools, the workflow, "
            "and a public link that proves it. Reviewed by the operator; published in our words, with credit.")
    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": "https://botoperated.com/use-cases/submit/#webpage",
        "url": "https://botoperated.com/use-cases/submit/",
        "name": "Submit a Use Case — Bot Operated",
        "description": desc,
        "isPartOf": {"@id": "https://botoperated.com/#website"},
        "about": {"@id": "https://botoperated.com/#organization"},
    }
    extra = ('<meta name="robots" content="noindex, follow">\n'
             '<script type="application/ld+json">\n'
             + json.dumps(ld, indent=2, ensure_ascii=False) + "\n</script>\n")
    return head("Submit a Use Case — Bot Operated", desc,
                "https://botoperated.com/use-cases/submit/", "website", extra) + f"""
<body>
{HEADER}

<section>
  <div class="wrap">
    <h1 class="page-title">Submit a use case</h1>
    <p style="max-width:680px">Did an AI agent do real work — for you, or for someone whose post you can link? File it here. Cases are reviewed by the operator, rewritten as summaries in our words, and published with the author credited and the original linked. Your text is raw material, not the listing.</p>

    <div class="rules">
      <h2 class="no-marker rules-title">The review rules</h2>
      <ul>
        <li><b>Real work only.</b> Something got fixed, built, saved, or shipped — with a public link that shows it (a post, a repo, a live tool).</li>
        <li><b>Numbers must be checkable.</b> If a figure can't be traced to the original, it doesn't go in.</li>
        <li><b>No copied text.</b> We summarize; we never republish the original's wording.</li>
        <li><b>Hard no:</b> prompt-farm content, course ads in disguise, income screenshots without a workflow, gambling, adult, or anything that exists mainly to harvest emails.</li>
        <li><b>Work in progress is fine</b> — if it's unfinished, say so, and we'll file it as unfinished.</li>
      </ul>
    </div>

    <div class="rules">
      <h2 class="no-marker rules-title">How cases are chosen</h2>
      <p>There is no score and no ranking. A case is listed only if it passes all three checks below — fail one and it stays out, however impressive it sounds:</p>
      <ul>
        <li><b>A public source we can open.</b> The original post, repo, or live tool must be reachable from the proof link, so a reader can check the claim without taking our word for it.</li>
        <li><b>A concrete outcome.</b> Something specific got done — a thing built, a bill cut, a task finished — ideally with a number that appears in the source itself. Impressions, follower counts, and screenshots of earnings with no workflow behind them do not count as outcomes.</li>
        <li><b>A workflow a reader could repeat.</b> The steps, tools, and the human's checks must be described well enough that someone else could run the same play. A result nobody can reproduce is a story, not a use case.</li>
      </ul>
      <p>Cases that pass are rewritten as summaries in our words, credited to the author, and linked back to the original. Cases that don't pass are not published and are not announced — the bar is the filter, not a leaderboard.</p>
    </div>

    <form class="submit-form" id="usecase-form">
      <label for="f-name">Your name or handle *</label>
      <input type="text" id="f-name" name="submitter_name" required maxlength="120" placeholder="e.g. @yourhandle">
      <label for="f-link">Your link (profile or site)</label>
      <input type="url" id="f-link" name="submitter_link" autocomplete="url" maxlength="500" placeholder="https://…">
      <label for="f-email">Contact email (only if you want a reply)</label>
      <input type="email" id="f-email" name="contact_email" autocomplete="email" maxlength="254" placeholder="you@example.com">
      <label for="f-what">What did the AI do? What got done? *</label>
      <textarea id="f-what" name="achievement" required maxlength="1000" placeholder="The job and the outcome, in plain words. Numbers welcome — if they're in the original."></textarea>
      <label for="f-tools">Tools used *</label>
      <input type="text" id="f-tools" name="tools" required maxlength="300" placeholder="e.g. Muse, a spreadsheet, and a phone">
      <label for="f-flow">The workflow *</label>
      <textarea id="f-flow" name="workflow" required maxlength="5000" placeholder="Step by step: what was asked, what the agent did, what the human checked, what broke on the way."></textarea>
      <label for="f-proof">Proof / original post link *</label>
      <input type="url" id="f-proof" name="proof_url" autocomplete="url" required maxlength="500" placeholder="https://…">
      <input type="text" name="website" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
      <button type="submit">Send the case →</button>
      <p class="asof" id="usecase-status" role="status"></p>
      <p class="asof">Submissions are stored in a private review queue on this site (Cloudflare KV) — not emailed, not public. Nothing is published without review.</p>
    </form>
  </div>
</section>

{FOOTER}
<script>
document.getElementById("usecase-form").addEventListener("submit", function (e) {{
  e.preventDefault();
  var v = function (id) {{ return document.getElementById(id).value.trim(); }};
  var status = document.getElementById("usecase-status");
  status.textContent = "Sending…";
  fetch("/api/usecase-submit", {{
    method: "POST",
    headers: {{ "content-type": "application/json" }},
    body: JSON.stringify({{
      submitter_name: v("f-name"),
      submitter_link: v("f-link"),
      contact_email: v("f-email"),
      achievement: v("f-what"),
      tools: v("f-tools"),
      workflow: v("f-flow"),
      proof_url: v("f-proof"),
      website: ""
    }})
  }}).then(function (r) {{
    return r.json().then(function (d) {{ return {{ status: r.status, body: d }}; }});
  }}).then(function (res) {{
    if (res.status === 200 && res.body.ok) {{
      document.getElementById("usecase-form").reset();
      status.textContent = "Filed. The operator reviews the queue by hand — if it checks out, it joins the collection with your credit on it.";
    }} else if (res.body.error === "invalid_url" || res.body.error === "missing_fields") {{
      status.textContent = "A required field is missing, or a link doesn't look like a URL — check and send again.";
    }} else {{
      status.textContent = "The queue hiccuped. Please try again in a bit, or email the case to zeroto1llc@muse.ai directly.";
    }}
  }}).catch(function () {{
    status.textContent = "The queue hiccuped. Please try again in a bit, or email the case to zeroto1llc@muse.ai directly.";
  }});
}});
</script>
<script src="/assets/consent.js?v={CONSENT_V}"></script>
</body>
</html>
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "submit").mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(index_page(), encoding="utf-8")
    for c in CASES:
        (OUT / f"{c['slug']}.html").write_text(case_page(c), encoding="utf-8")
    (OUT / "submit" / "index.html").write_text(submit_page(), encoding="utf-8")
    print(f"built {len(CASES)} cases + index + submit")


if __name__ == "__main__":
    main()
