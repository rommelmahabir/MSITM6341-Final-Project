# Rommel's AI Use Log

Tool for all entries: Claude (Anthropic). I kept a detailed session-by-session log separately; this is the summary for the repository.

## 11/26–11/27: Setup and data layer
- What I asked: steps to create the public repo, the project scaffold matching our proposal, and the data layer for issue #3
- What I used: the folder structure, `requirements.txt`, `.env.example`, the app factory with two Blueprints, the three-table schema in `data/db.py`, and `get_rate()` with caching, a timeout and one retry
- What I changed or checked myself: ran the app on Python 3.10.2, checked `/` and `/api/health`, confirmed `.env`, `.venv` and the database aren't tracked, and ran a live lookup (JPY to USD 0.0062745) with the second lookup coming from the cache

## 11/28–11/29: Reviews and page routes
- What I asked: how to respond to Rejin's review of the data layer, how to review teammates' first pull requests, how Frankfurter answers an unknown currency and a weekend date, and the page routes
- What I used: a fix that turns a malformed API answer into `RateServiceError`, review checklists, two curl commands, and `routes/pages.py` with 400/404/503 handling
- What I changed or checked myself: ran the curl commands myself (XYZ returns 422, a Sunday returns 200), which decided Decision Log row 7; tested the routes in the browser and with curl, end to end (5,000 JPY = 31.37 USD), and with Wi-Fi off (cached rate, then 503); merged PRs #6, #7, #8, #9 and #10

## 11/30–12/1: Budget summary, rate history and the signal
- What I asked: `summarize()` with pandas, `get_history()` and the exchange signal, the Part B task guides for teammates, and pinned versions that work on Python 3.10 and 3.13
- What I used: `services/budget.py`, `get_history()`, `services/exchange_signal.py`, three step-by-step guides, and the pinned `requirements.txt`
- What I changed or checked myself: checked the summary against my real trip (112.91 spent, 3.8% used), ran each file live on my Mac (31 days of history; USD to JPY Favorable, z = 0.84), opened PRs #17, #18 and #22, and merged #17 to #21 after teammates' reviews

## 12/2–12/3: Reviews and merges
- What I asked: help reviewing PRs #23 to #27 against each guide, and the README and fresh-clone guide for Rejin
- What I used: test results from Claude's workspace (28 passed on Python 3.10 and 3.13, every guide check), review comments, and the README text
- What I changed or checked myself: read each PR page myself before approving; merged #22, #23, #26 and #27; reviewed #25 after it was merged; pulled main on my Mac and confirmed 28 passed and the dashboard, signal and delete all work

## 12/3–12/4: Screenshots, slides and report
- What I asked: which screenshots to take, a slide deck, a way to demo the offline fallback while presenting over Teams, and the report sections I own
- What I used: a screenshot list and PR text, the deck draft, a way to cut only the app off from the rate API (`HTTPS_PROXY` pointed at a closed port), and drafts of report Sections 1 and 2, the data dictionary, References and `DECISION_LOG.md`
- What I changed or checked myself: took all 9 screenshots and retook the validation one after Claude found it showed the browser's check instead of the app's message; chose the deck's order and content; and edited the report sections so I can explain every part of them

## 12/5: README, slide notes and demo practice
- What I asked: a check of Rejin's README PR #29 against the tested version, how to fold teammates' slide notes into their slides, and status messages
- What I used: a comparison of PR #29 with the tested README, updated speaker notes, and group and private message drafts
- What I changed or checked myself: approved and merged PR #29; practised the offline demo on my Mac (app cut off from the API, expense saved with "(cached rate)", EUR shows the friendly 503 message)

## 12/5–12/6: Report Section 6, debug mode and presentation prep
- What I asked: a draft of report Section 6, whether to leave Flask's debug mode on for the demo, a way to compile the report like the midterm's, Q&A practice questions, a presenter run sheet, and help reviewing teammates' report PRs
- What I used: the Section 6 draft, a one-line change that turns debug mode off by default (PR #31), a script that builds the report PDF, the Q&A practice questions, the run sheet, and review comments for PRs #32 to #34
- What I changed or checked myself: decided to turn debug mode off after seeing that it hid our 500 page; made the change, ran the tests (28 passed) and checked the app started with debug off; ran the final rehearsal with the team and practised the demo from the run sheet; reviewed the three report PRs, merged #33, merged #32 after Sarvagya's fix, and merged #34 so the report could be compiled, asking Rajendra to finish his AI log in a follow-up PR; read Section 6 and this log entry before committing them
