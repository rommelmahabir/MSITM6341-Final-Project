
# 5. Testing

*Written by Rejin*

## 5.1 Approach

We test the app with pytest. There are 28 automated tests, and all of them run offline: none of them calls the real exchange-rate API, and each one uses its own empty database. The whole suite runs in about a second and gives the same result every time (Decision Log row 15).

Run them from the project folder with the virtual environment active:

```bash
python -m pytest -v
```

## 5.2 The test files

| File | Tests | What they check |
| --- | --- | --- |
| `tests/test_smoke.py` | 2 | The home page loads, and `/api/health` answers `{"status": "ok"}` |
| `tests/test_routes.py` | 12 | The pages and `/api/convert` from the outside, like a browser: creating a trip, the trip page, adding an expense and converting it, bad input (400), unknown trips (404), an unsupported currency, and the API being down, both with a cached rate to fall back on and with nothing cached (503) |
| `tests/test_services.py` | 14 | The functions underneath, called directly: the exchange-signal rules (Favorable, Unfavorable, Neutral, not enough data, flat rates), the budget summary (totals by category, no expenses, unknown trip, over budget) and the rate history (reading a saved Frankfurter answer, saving it to the cache, working offline from the cache, and the two error cases) |

The route tests check what a user or program sees; the service tests check the logic itself. Together they cover each layer of the app (Section 2.1).

## 5.3 How the tests stay offline

- **A throwaway database per test.** The `app` fixture in `tests/conftest.py` creates the app with a database in a temporary folder, so tests never touch the real `trip_planner.db`. The `client` fixture is a pretend browser that sends requests to it.

- **No live rate history.** An `autouse` fixture switches off the live 30-day rate history on the trip page for every test automatically. We added it in PR #25 after finding that 4 route tests still called the real API.

- **Faked API answers with `monkeypatch`.** Tests replace `requests.get` with a small `FakeResponse` class, which can return a real answer, pretend Frankfurter rejected a currency (422), or raise a connection error like a real outage. That is how the tests check the cached-rate fallback and the 503 message.

- **A saved real answer.** `tests/sample_responses/jpy_usd_history.json` is a real answer Frankfurter gave for JPY to USD over 12 days in November. The rate-history tests read it instead of going online, which checks that we read Frankfurter's real format correctly.

## 5.4 How we know the tests catch mistakes

A test that can never fail proves nothing. To check ours, I changed an expected value on purpose: with the health check's expected status changed from "ok" to "okay", pytest reported 1 failed. Changing it back made all the tests pass again.

## 5.5 Fresh-clone test

On December 5 I tested the setup instructions the way a new user would: on Windows, in a new empty folder (`C:\fresh-test`), following only the README's Windows steps in Command Prompt.

| Step | Result |
| --- | --- |
| Clone the repository | Done |
| Create and activate the virtual environment | Done |
| `pip install -r requirements.txt` | All pinned versions installed |
| `copy .env.example .env` | Done |
| `python app.py`, then open http://127.0.0.1:5001 | App started with an empty database ("No trips yet") |
| Create a trip and add a JPY expense | Converted and shown on the dashboard: 31.08 of 3,000 USD |
| Delete the expense | Row removed, totals updated |
| `python -m pytest -v` | 28 passed |
| App with the network cut off | Still loaded without crashing |

The README's setup instructions worked without any changes.

![Fresh clone: 28 tests passed in C:\fresh-test](../docs/screenshots/10-fresh-clone-tests.png)

![Fresh install: the app starts with no trips](../docs/screenshots/11-fresh-install-home.png)

![Fresh install: a new trip with a JPY expense on the dashboard](../docs/screenshots/12-fresh-install-dashboard.png)

## 5.6 What I built, by pull request

| Pull request | What it added |
| --- | --- |
| #7 | The test fixtures and the first two smoke tests (issue #5) |
| #21 | 12 page and API route tests (issue #15, Part 1) |
| #24 | 14 service tests and the saved Frankfurter sample (issue #15, Part 2) |
| #25 | The autouse fixture that keeps every test offline |
| #29 | The README with setup for Mac and Windows |

I also reviewed PRs #1, #6, #10, #17 and #18, and tested PR #22 (pinned versions) on Windows with Python 3.13.
