"""
services/budget.py - trip budget summary
Owner: Rommel

Functions other modules can call:
    summarize(trip_id) -> dict or None (None if the trip does not exist)
        {"budget": float, "spent": float, "remaining": float,
         "pct_used": float, "by_category": {category: total, ...}}
        Totals use each expense's stored converted_amount (home currency).
        by_category is built with pandas groupby, largest total first.

Expense categories (shared with route validation):
    Food, Lodging, Transport, Activities, Other
"""

import pandas as pd

from data import db


def summarize(trip_id):
    """Return the budget summary for one trip, or None if there's no such trip."""
    trip = db.get_trip(trip_id)
    if trip is None:
        return None

    budget = trip["budget"]
    expenses = db.list_expenses(trip_id)

    if expenses:
        # One row per expense; sqlite3.Row -> dict so pandas can read it
        df = pd.DataFrame([dict(row) for row in expenses])
        spent = float(df["converted_amount"].sum())
        totals = (df.groupby("category")["converted_amount"]
                    .sum()
                    .sort_values(ascending=False))
        by_category = {name: round(float(total), 2)
                       for name, total in totals.items()}
    else:
        # A new trip has no expenses yet: nothing to group
        spent = 0.0
        by_category = {}

    remaining = budget - spent              # negative means over budget
    pct_used = spent / budget * 100         # budget > 0 (database CHECK)

    return {
        "budget": round(budget, 2),
        "spent": round(spent, 2),
        "remaining": round(remaining, 2),
        "pct_used": round(pct_used, 1),
        "by_category": by_category,
    }
