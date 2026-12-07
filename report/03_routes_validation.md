# 3. Routes, Validation and the JSON API

*Written by Rajendra*

## 3.1 What the routes do

The routes are the web layer of the app. They read what the user or another program sent, check it, call the service layer to do the work, and turn the result or the error into the right HTTP answer. They never do calculations or call the exchange-rate API themselves: that is the job of the service functions `get_rate()`, `get_history()`, `exchange_signal()` and `summarize()` (Section 2). Keeping the two apart means each part can change without breaking the other (Decision Log row 2).

I built the JSON routes in `routes/api.py`. They are registered with the prefix `/api`, so the route `/convert` in the code becomes `/api/convert` in the browser.

## 3.2 Checking the input

Two helper functions check the input. Both return a clear message instead of crashing on bad input:

| Helper | What it rejects | Example message |
| --- | --- | --- |
| `check_amount(text)` | An empty amount, text that isn't a number, `nan` or `inf`, zero or a negative number | "amount must be greater than 0" |
| `check_currency(code, field_name)` | An empty code, or anything that isn't 3 letters | "from must be a 3-letter currency code, like USD" |

Currency codes are cleaned first with `.strip().upper()`, so "usd " is read as "USD". Query values are read with `request.args.get("name", "")`, which returns an empty string instead of raising an error when a value is missing.

Each route collects every problem in a list before answering, so one request reports all its mistakes at once, for example both a bad amount and a bad currency code. The answer is a 400 with the list: `{"errors": ["amount must be a number", "to must be a 3-letter currency code, like USD"]}` (row 12). The expense form on the trip page uses the same `check_amount()` and `check_currency()` helpers, so the pages and the API accept and reject input in exactly the same way.

## 3.3 The JSON routes

| Route | Inputs | Returns | Errors |
| --- | --- | --- | --- |
| `/api/convert` | amount, from, to | The amount converted at today's rate, the rate and the date | 400 bad input or unsupported currency; 503 rate service down and nothing cached |
| `/api/rates/history` | base, quote, days (7 to 365, default 30) | The daily rates for that many days | 400 bad input; 503 rate service down |
| `/api/signal` | base, quote | Favorable, Neutral or Unfavorable, today's rate, the 30-day average, the z-score and the reason | 400 bad input; 422 not enough history; 503 rate service down |
| `/api/trips/<id>/summary` | the trip number in the address | Budget, spent, remaining, percent used and totals by category | 404 unknown trip |
| `/api/health` | none | `{"status": "ok"}` | none |

For example, `/api/convert?amount=100&from=USD&to=EUR` returned a rate of 0.91423 and a result of 91.42 EUR when I tested it on November 30.

## 3.4 Choosing the status code

Each error has its own status code, so a program calling the API can tell what went wrong:

- **400 Bad Request:** the caller sent something wrong, such as a missing amount or a code like "US". Frankfurter answering 422 for an unknown code such as "XYZ" is also shown as a 400, because the mistake is in the request (row 7).
- **404 Not Found:** there is no trip with that number. The route `/api/trips/<int:trip_id>/summary` only matches whole numbers, so `/api/trips/abc/summary` is a 404 too.
- **422 Unprocessable:** the request was valid, but there are fewer than 20 days of rates, so the signal can't be worked out yet (row 11). A 400 would wrongly say the caller made a mistake.
- **503 Service Unavailable:** the exchange-rate service can't be reached and nothing is saved in the cache (row 6).

The order of the `except` blocks matters. `UnknownCurrencyError` is a more specific kind of `RateServiceError`, so it is caught first; otherwise an unknown currency would be reported as the service being down. When the service is down, `/api/convert` first tries the last saved rate and says so with `"used_cached_rate": true` in its answer.

## 3.5 Testing

I tested every route in the browser, including each error case and the offline case, following the checks in my task guides. The route tests in `tests/test_routes.py` (Section 5) also check `/api/convert` with no inputs and with a bad amount, and the full suite of 28 tests passes.

## 3.6 What I built, by pull request

| Pull request | What it added |
| --- | --- |
| #9 | Input checks for `/api/convert`: `check_amount()`, `check_currency()` and the 400 answers |
| #19 | Converting at today's rate in `/api/convert`, with the cached-rate fallback and the 503 answer |
| #23 | `/api/rates/history`, `/api/signal` and `/api/trips/<id>/summary` (closed issue #13) |