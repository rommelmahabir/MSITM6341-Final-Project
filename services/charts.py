
"""
services/charts.py - Plotly charts for the trip dashboard
Owner: Sarvagya

Each function builds a Plotly figure in Python and returns it as a JSON
string (the Lesson 10 pattern). trip.html hands that JSON to Plotly.js,
which draws the chart in the browser. Both return None when there's
nothing to draw, so the template can show an empty-state message instead.

Functions other modules can call:
    category_chart(by_category, home_currency) -> str or None
    rate_chart(history, home_currency, foreign) -> str or None
    plotly_js_source() -> str
        The Plotly.js library that matches the installed plotly package,
        served by the app itself so charts also work offline.
"""

import json

import plotly
import plotly.express as px
from plotly.offline import get_plotlyjs


def category_chart(by_category, home_currency):
    """Bar chart of spending per category, from summarize()['by_category']."""
    if not by_category:
        return None

    fig = px.bar(
        x=list(by_category.keys()),
        y=list(by_category.values()),
        labels={"x": "Category", "y": f"Spent ({home_currency})"},
        title="Spending by category",
    )
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)


def rate_chart(history, home_currency, foreign):
    """Line chart of the last 30 days of rates, from the trip page's history."""
    if not history:
        return None

    fig = px.line(
        x=[point["date"] for point in history],
        y=[point["rate"] for point in history],
        labels={"x": "Date", "y": f"{foreign} per 1 {home_currency}"},
        title=f"{home_currency} to {foreign}, last 30 days",
    )
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)


def plotly_js_source():
    """Return the Plotly.js code bundled with the plotly package."""
    return get_plotlyjs()
