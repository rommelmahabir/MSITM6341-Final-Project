# Data Dictionary

The app stores everything in one SQLite file, `trip_planner.db` (the name can be changed with `DATABASE_PATH` in `.env`). It is created automatically the first time the app starts and is not stored in the repository. Row numbers in brackets refer to `DECISION_LOG.md`.

## trips

One row per trip.

| Column | What it means | Type | Rules |
| --- | --- | --- | --- |
| id | Unique trip number | Integer | Primary key, assigned automatically |
| name | The trip's name, for example "Tokyo" | Text | Required |
| home_currency | The currency the budget is in, for example USD | Text | Required; a 3-letter code |
| budget | The trip budget, in the home currency | Number | Must be greater than 0 |
| start_date | First day of the trip | Text (YYYY-MM-DD) | Required |
| end_date | Last day of the trip | Text (YYYY-MM-DD) | Required |

## expenses

One row per expense. Deleting a trip deletes its expenses.

| Column | What it means | Type | Rules |
| --- | --- | --- | --- |
| id | Unique expense number | Integer | Primary key, assigned automatically |
| trip_id | The trip it belongs to | Integer | Must match a trip's id |
| amount | The amount spent, in the currency it was paid in | Number | Must be greater than 0 |
| currency | The currency it was paid in, for example JPY | Text | A 3-letter code Frankfurter supports |
| rate | The exchange rate used: home currency per 1 unit of `currency` | Number | Saved when the expense is added (row 8) |
| converted_amount | `amount × rate`, in the home currency | Number | Saved when the expense is added; all totals use this |
| category | Food, Lodging, Transport, Activities or Other | Text | One of the five (row 12) |
| expense_date | The day the money was spent | Text (YYYY-MM-DD) | Today or earlier (row 12) |
| used_cached_rate | 1 if the rate service was down and the last saved rate was used | Integer (0/1) | Shown as "(cached rate)" in the table (row 6) |

## rate_cache

Every exchange rate the app has received from Frankfurter, one row per currency pair and date (row 5).

| Column | What it means | Type | Rules |
| --- | --- | --- | --- |
| base | The currency converted from | Text | Part of the primary key |
| quote | The currency converted to | Text | Part of the primary key |
| rate_date | The date the rate applies to | Text (YYYY-MM-DD) | Part of the primary key |
| rate | Units of `quote` per 1 unit of `base` | Number | Required |
| fetched_at | When the app received it | Text (date and time) | Required |
