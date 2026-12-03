"""
routes/pages.py - HTML page routes (Flask Blueprint)
Owner: Rommel

Routes (proposal Section 04):
    GET  /                          trip list + create-trip form
    POST /trips                     create a trip (400 on bad input)
    GET  /trips/<id>                trip page (404 if no such trip)
    POST /trips/<id>/expenses       add an expense (400 bad input, 404, 503)

Planned for the 12/3 MVP:
        POST /expenses/<id>/delete      delete an expense (404 if no such expense)
"""

import math
from datetime import date

from flask import (Blueprint, Response, abort, redirect, render_template,
                   request, url_for)

from data import db
from routes.api import check_amount, check_currency
from services.budget import summarize
from services.charts import category_chart, plotly_js_source, rate_chart
from services.exchange_signal import WINDOW_DAYS, signal_from_history
from services.rates import (RateServiceError, UnknownCurrencyError,
                            get_history, get_rate, last_cached_rate)

pages_bp = Blueprint("pages", __name__)

CATEGORIES = ["Food", "Lodging", "Transport", "Activities", "Other"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_date(text):
    """Turn "YYYY-MM-DD" into a date object, or return None if it isn't valid."""
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def main_foreign_currency(trip, expenses):
    """The foreign currency with the most spending (home-currency value), or None."""
    totals = {}
    for expense in expenses:
        if expense["currency"] != trip["home_currency"]:
            totals[expense["currency"]] = (totals.get(expense["currency"], 0)
                                           + expense["converted_amount"])
    if not totals:
        return None
    return max(totals, key=totals.get)


def show_trip_page(trip, errors, status):
    """Render trip.html with everything the dashboard needs.

    Template variables (contract for #14):
        trip, expenses, errors           as before
        summary      dict from budget.summarize()
        foreign      main foreign currency code, or None (no foreign expenses)
        history      list of {"date", "rate"} for home -> foreign, oldest
                     first; [] if no foreign currency or no rates available
        signal       dict from signal_from_history(), or None
    """
    expenses = db.list_expenses(trip["id"])
    summary = summarize(trip["id"])
    foreign = main_foreign_currency(trip, expenses)

    history = []
    signal = None
    if foreign:
        try:
            # One API call feeds both the chart and the signal
            history = get_history(trip["home_currency"], foreign, WINDOW_DAYS)
            signal = signal_from_history(trip["home_currency"], foreign, history)
        except RateServiceError:
            pass        # dashboard shows an empty state instead of an error

    category_chart_json = category_chart(summary["by_category"], trip["home_currency"])
    rate_chart_json = rate_chart(history, trip["home_currency"], foreign)
    
    return render_template("trip.html", trip=trip, expenses=expenses,
                           errors=errors, summary=summary, foreign=foreign,
                           history=history, signal=signal,
                           category_chart_json=category_chart_json,
                           rate_chart_json=rate_chart_json), status

@pages_bp.route("/plotly.js")
def plotly_js():
    """Serve Plotly.js from the app itself, so charts work without internet."""
    return Response(plotly_js_source(), mimetype="application/javascript")
# ---------------------------------------------------------------------------
# Trips
# ---------------------------------------------------------------------------

@pages_bp.route("/")
def index():
    """Trip list, plus the create-trip form (both in index.html)."""
    return render_template("index.html", trips=db.list_trips())


@pages_bp.route("/trips", methods=["POST"])
def create_trip():
    """Validate the create-trip form, save the trip, go to its page."""
    name = request.form.get("name", "").strip()
    home_currency = request.form.get("home_currency", "").strip().upper()
    budget_text = request.form.get("budget", "").strip()
    start = parse_date(request.form.get("start_date", ""))
    end = parse_date(request.form.get("end_date", ""))

    errors = []
    if name == "":
        errors.append("Trip name is required")

    currency_error = check_currency(home_currency, "Home currency")
    if currency_error:
        errors.append(currency_error)

    try:
        budget = float(budget_text)
    except ValueError:
        budget = None
    if budget is None or not math.isfinite(budget) or budget <= 0:
        errors.append("Budget must be a number greater than 0")

    if start is None or end is None:
        errors.append("Start and end dates must be valid dates")
    elif end < start:
        errors.append("End date can't be before the start date")

    if errors:
        # Show the list again with the messages; 400 = Bad Request
        return render_template("index.html", trips=db.list_trips(),
                               errors=errors), 400

    trip_id = db.add_trip(name, home_currency, budget,
                          start.isoformat(), end.isoformat())
    # Redirect after a successful POST, so refreshing the page
    # doesn't submit the form a second time
    return redirect(url_for("pages.trip_page", trip_id=trip_id))


@pages_bp.route("/trips/<int:trip_id>")
def trip_page(trip_id):
    """One trip with its expenses. Unknown ID: 404."""
    trip = db.get_trip(trip_id)
    if trip is None:
        abort(404)
    return show_trip_page(trip, [], 200)


# ---------------------------------------------------------------------------
# Expenses
# ---------------------------------------------------------------------------

@pages_bp.route("/trips/<int:trip_id>/expenses", methods=["POST"])
def add_expense(trip_id):
    """Validate, convert to the trip's home currency, save, go back to the trip."""
    trip = db.get_trip(trip_id)
    if trip is None:
        abort(404)

    # 1. Validate the form
    amount_text = request.form.get("amount", "").strip()
    currency = request.form.get("currency", "").strip().upper()
    category = request.form.get("category", "")
    expense_date = parse_date(request.form.get("expense_date", ""))

    errors = []
    amount, amount_error = check_amount(amount_text)   # Rajendra's helper
    if amount_error:
        errors.append(amount_error)

    currency_error = check_currency(currency, "Currency")
    if currency_error:
        errors.append(currency_error)

    if category not in CATEGORIES:
        errors.append("Category must be one of: " + ", ".join(CATEGORIES))

    if expense_date is None:
        errors.append("Date must be a valid date")
    elif expense_date > date.today():
        errors.append("Date can't be in the future")

    if errors:
        return show_trip_page(trip, errors, 400)

    # 2. Convert to the trip's home currency
    used_cached_rate = False
    try:
        rate = get_rate(currency, trip["home_currency"], expense_date.isoformat())
    except UnknownCurrencyError:
        # Must come BEFORE RateServiceError: it's a more specific kind of it
        return show_trip_page(trip, [f"Currency {currency} isn't supported"], 400)
    except RateServiceError:
        rate = last_cached_rate(currency, trip["home_currency"])
        if rate is None:
            return show_trip_page(
                trip,
                ["The exchange-rate service is unavailable. Please try again later."],
                503,
            )
        used_cached_rate = True

    # 3. Save. Rounding happens in the template, not here.
    db.add_expense(trip_id, amount, currency, rate, amount * rate,
                   category, expense_date.isoformat(), used_cached_rate)
    return redirect(url_for("pages.trip_page", trip_id=trip_id))

@pages_bp.route("/expenses/<int:expense_id>/delete", methods=["POST"])
def remove_expense(expense_id):
    """Delete one expense, then go back to its trip. Unknown ID: 404."""
    expense = db.get_expense(expense_id)
    if expense is None:
        abort(404)
    trip_id = expense["trip_id"]        # remember it before the row is gone
    db.delete_expense(expense_id)
    return redirect(url_for("pages.trip_page", trip_id=trip_id))
