# 2. Architecture and Data Layer

*Written by Rommel*

## 2.1 Layers

The app is a Flask application created by `create_app()` in `app.py`, with two Blueprints: `pages` for the HTML pages and `api` for the JSON routes under `/api` (Decision Log row 1). The code is split into four layers, and each layer only talks to the one below it (row 2):

| Layer | Files | Job |
| --- | --- | --- |
| Who asks | A browser, or any program calling `/api` | Sends requests |
| Routes | `routes/pages.py`, `routes/api.py` | Check the input, call a service, choose the HTTP answer (200, 302, 400, 404, 405, 422, 503) |
| Services | `services/rates.py`, `services/exchange_signal.py`, `services/budget.py`, `services/charts.py` | Do the work: exchange rates, the signal, budget totals, charts |
| Data | `data/db.py` (SQLite), the Frankfurter API | Store trips, expenses and saved rates; supply daily exchange rates |

Because routes never touch the database and services never build HTML, each member could own one layer's files and work in parallel through pull requests.

## 2.2 Database

The SQLite database has three tables, created by `init_db()` with `CREATE TABLE IF NOT EXISTS`, so a fresh clone starts with an empty database the first time the app runs (row 4). The columns are listed in `report/data_dictionary.md`.

- `trips`: one row per trip, with its home currency, budget and dates
- `expenses`: one row per expense, linked to a trip. Each row stores the rate used and the converted amount at the time it was added, so totals don't change when rates move later (row 8). It also records whether a cached rate was used.
- `rate_cache`: every exchange rate the app has received, one row per currency pair and date

The database also enforces simple rules as a second guard behind the route checks: a budget and an amount must be greater than 0, and deleting a trip deletes its expenses.

## 2.3 The rate client

`services/rates.py` is the only code that calls Frankfurter. `get_rate(base, quote, date)` works like this (rows 5 and 6):

1. **Cache:** if `rate_cache` already has that pair and date, return it straight away, with no network call.
2. **API:** otherwise ask Frankfurter, with a 5-second timeout and one retry if the request times out or the connection fails. Save the answer in the cache.
3. **API down:** if both attempts fail, the page route uses `last_cached_rate()`, the most recent saved rate for that pair. The expense is still saved and the table labels it "(cached rate)".
4. **Nothing cached:** the page shows a friendly "rate service unavailable" message (503) instead of an error page.

Two errors are kept apart (row 7). `UnknownCurrencyError` means Frankfurter answered 422, so the currency code isn't supported; the route shows it as a 400 message to the user. `RateServiceError` means the service couldn't be reached or sent an answer we couldn't read, which leads to the fallback above. A malformed answer is treated as a service error, not a crash.

`get_history(base, quote, days)` gets a range of daily rates in one call, for the 30-day chart and the signal, and saves every day in the cache. If the API is down, it returns the days already cached.

## 2.4 Budget summary

`summarize(trip_id)` in `services/budget.py` returns the budget, total spent, remaining, percent used and totals by category for one trip, or `None` if the trip doesn't exist (row 9). It adds up the stored converted amounts with a pandas `groupby`, largest category first. A trip over budget shows a negative remaining amount, so overspending is visible. The dashboard and `/api/trips/<id>/summary` both call this one function, so they always agree.

## 2.5 Exchange signal

`services/exchange_signal.py` answers "is today a good day to exchange?" for a currency pair (rows 10 and 11). It takes the last 30 days of rates and computes a z-score:

z = (today's rate − 30-day average) ÷ 30-day standard deviation

The average and the sample standard deviation come from Python's `statistics` module.

| z-score | Signal | Meaning |
| --- | --- | --- |
| 0.5 or more | Favorable | You get more of the foreign currency than usual |
| Between −0.5 and 0.5 | Neutral | Close to the usual rate |
| −0.5 or less | Unfavorable | You get less than usual |
| Fewer than 20 days of data | Not enough data | Too little history to judge; the API answers 422 |

If all 30 rates are the same, the standard deviation is 0, so the signal is Neutral with z = 0 instead of dividing by zero. For example, on December 3, 2026 the USD to JPY rate was 160.82 against a 30-day average of 159.28, a z-score of 2.17, so the signal was Favorable.

## 2.6 Setup and dependencies

The app runs on Python 3.10 to 3.13. Every library version is pinned in `requirements.txt` (row 16): Flask 3.1.3, requests 2.34.2, pandas 2.3.3, numpy 2.2.6, Plotly 7.2.0, python-dotenv 1.2.4 and pytest 9.2.0. The app runs on port 5001 because port 5000 is used by AirPlay Receiver on Macs (row 17). Setup steps for Mac and Windows are in the README.
