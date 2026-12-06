# 4. Pages, Dashboard and Charts

*Written by Sarvagya*

## 4.1 The pages

Everything a traveler sees is built from Jinja templates in the `templates/` folder. `base.html` holds the header, footer and styles that every page shares; the other pages extend it and fill in their own content, so the look stays the same everywhere.

| Template | What it shows |
| --- | --- |
| `base.html` | The shared layout: app name, page styles and footer |
| `index.html` | The list of trips and the form to create a new trip |
| `trip.html` | One trip: the dashboard, the form to add an expense, and the table of expenses |
| `404.html` | A friendly "page not found" page |
| `500.html` | A friendly "something went wrong" page |

When the user enters bad input, the page shows a clear message for each problem and saves nothing.

## 4.2 The trip dashboard

The trip page brings the key information together in one place, so a traveler can see where they stand at a glance:

- **Budget:** total spent, the budget, percent used and the amount remaining, all in the home currency, with a progress bar. At 90% or more, a warning appears: "Heads up: you've used 98.0% of your budget."
- **Spending by category:** a bar chart of the totals for Food, Lodging, Transport, Activities and Other.
- **Exchange signal:** a box showing Favorable, Neutral or Unfavorable for the trip's foreign currency, today's rate, the 30-day average and the reason. The box is coloured by the signal, and the word is always written out, so it doesn't rely on colour alone.
- **Exchange rate over 30 days:** a line chart of the daily rate.
- **Expenses:** a table with each expense's amount, currency, rate, converted amount, category and date. An expense saved while the rate service was down is labelled "(cached rate)".

The numbers come from `summarize()` and the signal from `exchange_signal()` (Section 2); the dashboard's job is to present them clearly.

![Trip dashboard: budget, progress bar and spending by category](../docs/screenshots/02-dashboard.png)

![Exchange signal and the 30-day rate chart](../docs/screenshots/03-exchange-signal.png)

![The 90% budget warning](../docs/screenshots/09-budget-warning.png)

## 4.3 How the charts work

The charts are built in Python with Plotly Express in `services/charts.py`, following the pattern from Lesson 10. `category_chart()` and `rate_chart()` each build a figure and return it as a JSON string. The trip page hands that JSON to Plotly.js, which draws the chart in the browser.

When there is nothing to draw, the functions return `None` and the page shows a short message instead of an empty chart: "Add an expense to see spending by category", or a note that rate history is unavailable when the service is down and nothing is cached.

Plotly.js is served by the app itself at `/plotly.js`, from the installed `plotly` package, instead of from the internet. That means the charts still draw when there is no network (Decision Log row 14), which matters for the offline demo.

## 4.4 Deleting an expense

Each expense row has a **Delete** button. It sends a POST request to `/expenses/<id>/delete`, after the browser asks "Delete this expense?". The route deletes the row and sends the user back to the trip page, where the totals and charts update straight away.

Delete only answers POST, never a plain link (row 13): visiting `/expenses/<id>/delete` in the address bar returns 405, and an expense number that doesn't exist returns 404.

![Expense table with Delete buttons and the add-expense form](../docs/screenshots/04-expenses.png)

## 4.5 Error pages

Two error handlers in `app.py` make sure a problem never shows a raw error. For an address under `/api`, they answer in JSON, such as `{"errors": ["Not found"]}`, so programs get a format they can read. For every other page, they show the friendly `404.html` or `500.html` page with a link back to the trips list.

![The custom 404 page for /trips/999](../docs/screenshots/06-not-found.png)

## 4.6 What I built, by pull request

| Pull request | What it added |
| --- | --- |
| #8 | The page templates `base.html`, `index.html` and `trip.html`, and `preview_templates.py`, a helper that previews them with sample data |
| #20 | The custom 404 and 500 pages and the error handlers (issue #16, Part A) |
| #26 | Deleting an expense (issue #16, Part B) |
| #27 | The trip dashboard: the budget bar and 90% warning, the Plotly charts, the signal box, and Plotly.js served by the app (issue #14) |

I also reviewed Rommel's PRs #17 and #18, and suggested sorting the rate history by date, which was added to #18.
