
# Trip Budget & Currency Planner

A Flask web app for planning a trip budget in your home currency while you spend in another one. Create a trip with a budget, add expenses in any supported currency, and the app converts each one at that day's exchange rate, tracks how much of the budget is used, charts spending by category, and tells you whether today is a good day to buy the foreign currency.

MSITM 6341 (Python), Dallas Baptist University · Group B final project

## Features

- **Trips and expenses**: create a trip with a home currency and budget; add expenses in any currency; delete an expense.
- **Automatic conversion**: each expense is converted to the trip's home currency at the rate for its date, using the free [Frankfurter](https://frankfurter.dev) exchange-rate API (no API key needed).
- **Dashboard**: budget used with a progress bar and a warning at 90%, a bar chart of spending by category, and a 30-day exchange-rate line chart (Plotly).
- **Exchange signal**: compares today's rate with the 30-day average (a z-score) and labels it Favorable, Neutral or Unfavorable, with the reason.
- **Works offline**: every rate is cached in SQLite. If the API is down, the app uses the last cached rate and labels it "(cached rate)"; with nothing cached it shows a friendly message instead of crashing. Plotly is served by the app itself, so charts also draw without internet.
- **JSON API** under `/api` for other programs (see below).
- **Tests**: 28 pytest tests that run fully offline, using a saved real Frankfurter response.

## Requirements

- Python 3.10 to 3.13 (tested on 3.10 on Mac and 3.13 on Windows)
- Git
- Internet for live exchange rates (the app still runs without it; see "Works offline")

## Setup and run

Do these steps once, in a terminal, from the folder where you keep your projects.

### Mac (Terminal)

```bash
git clone https://github.com/rommelmahabir/MSITM6341-Final-Project.git
cd MSITM6341-Final-Project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 app.py
```

### Windows (Command Prompt)

```cmd
git clone https://github.com/rommelmahabir/MSITM6341-Final-Project.git
cd MSITM6341-Final-Project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

Then open **http://127.0.0.1:5001** in a browser. The database file (`trip_planner.db`) is created automatically the first time the app starts, so a fresh install starts with no trips. Press **Ctrl+C** in the terminal to stop the app.

**Next time**, you only need to `cd` into the folder, activate the virtual environment (`source .venv/bin/activate` on Mac, `.venv\Scripts\activate` on Windows), and run the app.

**Why port 5001?** On Macs, AirPlay Receiver already uses Flask's default port 5000.

### Settings (`.env`)

`.env` is not committed to Git; `.env.example` is the template. The app also runs without a `.env` file, using the defaults below.

| Setting | What it does | Default |
|---|---|---|
| `SECRET_KEY` | Flask's secret key | `dev-only-change-me` |
| `DATABASE_PATH` | Name of the SQLite database file | `trip_planner.db` |

## Using the app

1. On the home page, create a trip: name, home currency (for example `USD`), budget, and dates.
2. Open the trip and add an expense: amount, currency (for example `JPY`), category, and date (today or earlier).
3. The dashboard updates: budget used, spending by category, and, once you've added a foreign-currency expense, the exchange signal and the 30-day rate chart.
4. Use **Delete** on any expense row to remove it (the app asks you to confirm).

Bad input (a negative amount, an unknown currency code, a future date) shows a clear message on the page and nothing is saved.

## Running the tests

With the virtual environment active, from the project folder:

```bash
python -m pytest -v
```

(On Mac, `python3 -m pytest -v` also works.) You should see **28 passed**:

| File | Tests | What they cover |
|---|---|---|
| `tests/test_smoke.py` | 2 | The home page loads and the health check answers |
| `tests/test_routes.py` | 12 | Trips, expenses and `/api/convert`: 400, 404 and 503 handling, and the cached-rate fallback |
| `tests/test_services.py` | 14 | Exchange-signal rules, budget totals, rate history and caching |

No test uses the internet. `tests/conftest.py` gives every test its own throwaway database and switches off live rate history, and `tests/sample_responses/jpy_usd_history.json` is a saved real Frankfurter answer that the rate tests read.

## JSON API

All routes use GET and return JSON. Errors come back as `{"errors": [...]}`.

| Route | Returns | Errors |
|---|---|---|
| `/api/health` | `{"status": "ok"}` | none |
| `/api/convert?amount=100&from=USD&to=EUR` | The amount converted at today's rate | 400 bad input, 503 rate service down |
| `/api/rates/history?base=USD&quote=JPY&days=30` | Daily rates (days 7 to 365, default 30) | 400 bad input, 503 rate service down |
| `/api/signal?base=USD&quote=JPY` | Favorable / Neutral / Unfavorable, today's rate, 30-day average, z-score, reason | 400 bad input, 422 not enough history, 503 rate service down |
| `/api/trips/<id>/summary` | Budget, spent, remaining, % used, totals by category | 404 unknown trip |

## How it's built

The app is split into layers so each part can change without breaking the others:

```text
app.py               creates the Flask app and connects the pieces; error pages
routes/pages.py      HTML pages: trips, expenses, delete, dashboard
routes/api.py        JSON routes under /api, with input validation
services/rates.py    Frankfurter client: SQLite cache first, then the API (5 s timeout, 1 retry)
services/exchange_signal.py   30-day mean, standard deviation and z-score -> signal
services/budget.py   budget totals and spending by category
services/charts.py   Plotly Express charts, sent to the page as JSON
data/db.py           SQLite tables (trips, expenses, rate_cache) and queries
templates/           Jinja2 HTML pages, including 404 and 500 pages
tests/               pytest suite (runs offline)
docs/screenshots/    screenshots of the finished app
report/              the project report: one Markdown file per section, plus the compiled PDF
ai-use/              each member's AI use log
DECISION_LOG.md      every design decision, with the reason
preview_templates.py development helper: previews the page templates with sample data on port 5002
```

**Exchange signal:** z = (today's rate − 30-day average) ÷ 30-day standard deviation. z ≥ 0.5 is Favorable (more foreign currency per home unit than usual), z ≤ −0.5 is Unfavorable, anything between is Neutral. With fewer than 20 days of rates it says "Not enough data" instead of guessing.

## Troubleshooting

| What you see | Fix |
|---|---|
| `python3: command not found` (Mac) or `python is not recognized` (Windows) | Install Python 3.10 to 3.13 from python.org; on Windows, tick "Add python.exe to PATH" |
| `ModuleNotFoundError: No module named 'flask'` | The virtual environment isn't active: run the activate command, then `pip install -r requirements.txt` |
| `Address already in use` / port 5001 busy | Another copy of the app is running: stop it with Ctrl+C, or close that terminal |
| Windows: "running scripts is disabled" when activating | You're in PowerShell: switch the VS Code terminal to Command Prompt (the dropdown next to the + in the terminal panel) and run the activate command again |
| Expenses show "(cached rate)" or the signal says data is unavailable | No internet or Frankfurter is down; the app is using its cache, which is expected |

## Team

| Member | Owned |
|---|---|
| Rommel Mahabir | Exchange-rate client with caching and fallback, SQLite data layer, exchange signal, budget summary, page routes |
| Rajendra Konduru | Input validation and the `/api` JSON routes |
| Sarvagya Dubey | Page templates, error pages, delete expense, the dashboard and Plotly charts |
| Rejin Sudarsanan Reji | Test suite with saved sample responses, README, fresh-clone test |

Work was done on feature branches with pull requests reviewed by another member before merging. AI tools were used during development; each member documents their own use in their AI use log.

Exchange rates: [Frankfurter](https://frankfurter.dev), free and open source.
