# 1. Introduction

## 1.1 The problem

When people travel abroad, they usually set a budget in their home currency but spend in another one. Every expense has to be converted at that day's exchange rate, rates change daily, and it's hard to tell at a glance how much of the budget is left or whether it's a good day to exchange money.

Our user story, from the project proposal: *as a traveler, I want to log expenses in any currency and see my budget in my home currency, so I know where I stand and when to exchange money.*

## 1.2 Objective

Build a Python web application with Flask that turns live exchange rates into trip-budget decisions. A traveler creates a trip with a budget in their home currency, adds expenses in any supported currency, and the app:

- converts each expense at the exchange rate for its date
- tracks spent, remaining and percent of budget used, by category
- shows a chart of spending by category and a 30-day chart of the exchange rate
- labels the day Favorable, Neutral or Unfavorable for exchanging money, with the reason
- keeps working when the exchange-rate service is down

## 1.3 Scope

| In scope | Out of scope |
| --- | --- |
| Trips and expenses in any currency Frankfurter supports, including deleting an expense | User accounts and logins |
| Automatic conversion at the rate for each expense's date | Online hosting; the app runs on one computer |
| A budget dashboard with Plotly charts and a 90% warning | Mobile apps |
| An exchange-rate signal based on the last 30 days | Predicting future exchange rates |
| A JSON API under `/api` | Payments or bank connections |
| An offline test suite and setup instructions for Mac and Windows | |

## 1.4 Data source

Exchange rates come from the Frankfurter API (https://frankfurter.dev), a free, open-source service that publishes daily reference rates and needs no API key. The app calls version 2 of the API for a single rate on a date (`/v2/rate/{base}/{quote}?date=…`) and for a range of dates (`/v2/rates`). Every rate the app receives is saved in its own SQLite database, which is described in the data dictionary (`report/data_dictionary.md`). Trips and expenses are entered by the user; no other data is used.

## 1.5 How the report is organized

Section 2 explains the architecture and data layer, Section 3 the routes and validation, Section 4 the pages and dashboard, and Section 5 the testing. Section 6 covers how we worked, the challenges we faced and what we would add next. Each section is written by the member who built that part. Design decisions and their reasons are listed in `DECISION_LOG.md`; row numbers in brackets refer to it.
