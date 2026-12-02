
"""
tests/test_services.py - tests for the service layer (issue #15, part 2)
Owner: Rejin

These test the "engine" functions directly, without going through pages:
    signal_from_history()   the Favorable / Neutral / Unfavorable rules
    summarize()             the budget totals
    get_history()           reading Frankfurter's answer and caching it

No test calls the real API. Rate-history tests feed get_history() a saved
copy of a real Frankfurter answer (tests/sample_responses/), or a fake
error, by replacing requests.get with monkeypatch.

Run from the project folder:
    python -m pytest -v
"""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest
import requests

import services.rates as rates
from data import db
from services.budget import summarize
from services.exchange_signal import signal_from_history
from services.rates import (RateServiceError, UnknownCurrencyError,
                            get_history, get_rate)

SAMPLES = Path(__file__).parent / "sample_responses"


def make_history(rate_list):
    """Turn a list of rates into a history list, one day apart, ending today."""
    today = date.today()
    count = len(rate_list)
    return [{"date": (today - timedelta(days=count - 1 - i)).isoformat(),
             "rate": rate}
            for i, rate in enumerate(rate_list)]


class FakeResponse:
    """Stands in for the object requests.get() returns."""

    def __init__(self, status_code, body):
        self.status_code = status_code
        self.body = body

    def json(self):
        return self.body


# ---------------------------------------------------------------------------
# Exchange signal: 29 ordinary days, then "today" (the last number)
# ---------------------------------------------------------------------------

ORDINARY_DAYS = [150.0, 150.5, 151.0] * 9 + [150.0, 150.5]  # 29 days


def test_signal_favorable_when_today_is_high():
    result = signal_from_history("USD", "JPY", make_history(ORDINARY_DAYS + [153.0]))
    assert result["signal"] == "Favorable"
    assert result["z_score"] >= 0.5


def test_signal_unfavorable_when_today_is_low():
    result = signal_from_history("USD", "JPY", make_history(ORDINARY_DAYS + [148.0]))
    assert result["signal"] == "Unfavorable"
    assert result["z_score"] <= -0.5


def test_signal_neutral_when_today_is_normal():
    result = signal_from_history("USD", "JPY", make_history(ORDINARY_DAYS + [150.5]))
    assert result["signal"] == "Neutral"


def test_signal_not_enough_data():
    result = signal_from_history("USD", "JPY", make_history([150.0] * 10))
    assert result["signal"] == "Not enough data"
    assert result["z_score"] is None


def test_signal_flat_rates_do_not_divide_by_zero():
    result = signal_from_history("USD", "JPY", make_history([150.0] * 30))
    assert result["signal"] == "Neutral"
    assert result["z_score"] == 0.0


# ---------------------------------------------------------------------------
# Budget summary
# ---------------------------------------------------------------------------

def test_summary_totals_by_category(app):
    with app.app_context():
        trip_id = db.add_trip("Tokyo", "USD", 3000, "2026-11-20", "2026-11-25")
        db.add_expense(trip_id, 5000, "JPY", 0.0062745, 31.3725, "Food", "2026-11-20")
        db.add_expense(trip_id, 12000, "JPY", 0.0062719, 75.2628, "Transport", "2026-11-29")
        db.add_expense(trip_id, 1000, "JPY", 0.0062719, 6.2719, "Food", "2026-11-18")
        summary = summarize(trip_id)

    assert summary["spent"] == 112.91
    assert summary["remaining"] == 2887.09
    assert summary["pct_used"] == 3.8
    assert summary["by_category"] == {"Transport": 75.26, "Food": 37.64}


def test_summary_with_no_expenses(app):
    with app.app_context():
        trip_id = db.add_trip("Empty", "USD", 500, "2026-11-20", "2026-11-25")
        summary = summarize(trip_id)

    assert summary["spent"] == 0
    assert summary["by_category"] == {}


def test_summary_unknown_trip_is_none(app):
    with app.app_context():
        assert summarize(999) is None


def test_summary_over_budget(app):
    with app.app_context():
        trip_id = db.add_trip("Paris", "USD", 100, "2026-11-20", "2026-11-25")
        db.add_expense(trip_id, 120, "USD", 1.0, 120.0, "Lodging", "2026-11-21")
        summary = summarize(trip_id)

    assert summary["spent"] == 120.0
    assert summary["remaining"] == -20.0  # negative, not hidden
    assert summary["pct_used"] == 120.0


# ---------------------------------------------------------------------------
# Rate history (requests.get is replaced, so nothing goes online)
# ---------------------------------------------------------------------------

def test_history_reads_a_saved_frankfurter_answer(app, monkeypatch):
    sample = json.loads((SAMPLES / "jpy_usd_history.json").read_text())
    monkeypatch.setattr(
        rates.requests, "get",
        lambda url, params=None, timeout=None: FakeResponse(200, sample)
    )

    with app.app_context():
        history = get_history("JPY", "USD", 30)

    assert len(history) == 12
    assert history[0] == {"date": "2026-11-16", "rate": 0.0062592}


def test_history_is_saved_to_the_cache(app, monkeypatch):
    sample = json.loads((SAMPLES / "jpy_usd_history.json").read_text())
    monkeypatch.setattr(
        rates.requests, "get",
        lambda url, params=None, timeout=None: FakeResponse(200, sample)
    )

    with app.app_context():
        get_history("JPY", "USD", 30)

        def no_internet(url, params=None, timeout=None):
            raise requests.ConnectionError("offline")

        monkeypatch.setattr(rates.requests, "get", no_internet)

        # 11/20 came from the history call, so this is a cache hit
        assert get_rate("JPY", "USD", "2026-11-20") == 0.0062745


def test_history_offline_uses_cached_days(app, monkeypatch):
    days = make_history([150.0, 150.5, 151.0])
    monkeypatch.setattr(
        rates.requests, "get",
        lambda url, params=None, timeout=None: FakeResponse(200, days)
    )

    with app.app_context():
        get_history("USD", "JPY", 30)

        def no_internet(url, params=None, timeout=None):
            raise requests.ConnectionError("offline")

        monkeypatch.setattr(rates.requests, "get", no_internet)
        assert get_history("USD", "JPY", 30) == days


def test_history_offline_with_nothing_cached_raises(app, monkeypatch):
    def no_internet(url, params=None, timeout=None):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(rates.requests, "get", no_internet)

    with app.app_context():
        with pytest.raises(RateServiceError):
            get_history("GBP", "CHF", 30)


def test_history_unknown_currency_raises(app, monkeypatch):
    monkeypatch.setattr(
        rates.requests, "get",
        lambda url, params=None, timeout=None: FakeResponse(422, {})
    )

    with app.app_context():
        with pytest.raises(UnknownCurrencyError):
            get_history("XYZ", "USD", 30)
