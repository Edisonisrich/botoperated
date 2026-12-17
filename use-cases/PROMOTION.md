# Use-Cases Promotion Log

## 2026-12-17 — Batch 2 launch (28 cases)

### Announcement posts

| Platform | Status | Notes |
|---|---|---|
| Facebook Page "Bot Operated" | **Blocked — approval not granted** | Draft create via facebook-cli (`pages drafts create`, Page 1455742987630263, Bauhaus card `social/usecases-launch-card.png`) raised an egress approval card twice; first attempt died in a service restart, second timed out unanswered (`approval_expired`). Nothing was published — verified via `pages posts list` (latest post still 2026-12-16). Needs the user to approve the card, or a browser session, to go out. Copy is ready (see below). |
| Threads @botoperatedhq | **Not attempted — needs live browser** | threads-cli is bound only to the personal account (changjyd). Brand-account posting has always gone through the logged-in browser session; a generic subagent cannot operate it. Copy + image are ready for the parent agent's browser route. |
| Instagram @botoperatedhq | **Not attempted — needs live browser** | instagram-cli is likewise bound only to the personal account (changjyd). Never post brand content from the personal account. Copy + image ready. |
| X @botoperatedhq | Skipped | Known 403 bot wall (standing condition since 2026-12-16). |

Ready-to-post copy (main post, no link; link goes in the top self-reply):

> 28 real AI workflows. Documented. With sources.
>
> An agent warms the Tesla before the school run. An AI guessed a phone PIN from a video that never showed the screen. Four shredded documents, rebuilt in 20 minutes.
>
> 5 cases are ours — receipts in the public ledger. 23 are curated, every figure credited to its author.
>
> Thanks @ian7863, @lanhua_liz, @daytrader_ed — your cases are filed, linked and credited. *(Threads version; FB version omits the handles.)*

Self-reply: `The file: https://botoperated.com/use-cases/ — did an AI do real work for you? Submissions are open on the same page.`
Image: `social/usecases-launch-card.png` (1200×630 Bauhaus card, visually checked).

Note: because no announcement went out today, the 21:30 daily-post cron's "already posted today" guard will NOT trigger — tonight's ledger flash will run as scheduled. That is the correct fallback, not an error.

### External submissions

| Target | Status | Notes |
|---|---|---|
| Musecases (musecases.netlify.app) | No channel | Per the batch-1 teardown (COMPETITORS.md): no public submission form; the operator harvests cases from X himself. Nothing to submit. Our own submission page is the intake instead. |
| ShipWithMuse (shipwithmuse.live) | Needs browser session | Has a public /submit page, but it is a web form — requires the live browser, which a generic subagent cannot operate. Hand to the parent agent if wanted. (Their in-feed sponsored card is $100/week — paid, not used; free submissions only per house rules.) |
| AI tool directories | Not attempted | Directory listings index *tools*, not case write-ups; the fleet's tools already live in our own /directory/. No free directory with a use-case submission channel was identified in this pass. |

### What did ship today

- Batch 2 live: 28 cases at https://botoperated.com/use-cases/ (commit 40bd5f9), tool/job filters, related-case links + copy-link on every case page, sitemap updated (36 URLs), check.py green except the 11 pre-existing ep01v3-sync/venv template failures (not ours, untouched).

### Verified 2026-12-17 evening (post-browser-task check)

- Threads: main post + link self-reply live (DhCjg-6ns2v / DhCjpFLHiMK).
- Instagram: post live (DhCqSzICuyL), 1 comment.
- ShipWithMuse: free submission received — chatform receipt email 2026-12-17 17:09 CST to zeroto1llc@gmail.com. Do not resubmit.
- Facebook page post was already live; only the page-identity link comment was skipped (no FB login in cloud browser).
