"""
services/rates.py - Frankfurter exchange-rate client with SQLite cache
Owner: Rommel

API: https://api.frankfurter.dev/v2/rate/{base}/{quote}?date=YYYY-MM-DD
(free, no key; caching encouraged). Every lookup checks rate_cache first,
then calls the API (5 s timeout, 1 retry on network errors), then saves
the result to rate_cache.

Functions other modules can call:
    get_rate(base, quote, on_date)  -> float
        Rate for 1 unit of base in quote on that date (e.g. JPY -> USD).
        Raises RateServiceError if the API fails and nothing is cached.
    last_cached_rate(base, quote)   -> float or None
        Most recent cached rate; the fallback when the API is unreachable.
    get_history(base, quote, days)  -> list of {"date": str, "rate": float}
        One rate per calendar day for the last `days` days, oldest first
        (Frankfurter v2 blends sources, so weekends have rates too).
        Every day is saved to rate_cache. If the API is down, returns the
        cached days in that range; raises RateServiceError if there are none.
"""

from datetime import date, datetime, timedelta

import requests

from data.db import get_db

API_URL = "https://api.frankfurter.dev/v2/rate"
HISTORY_URL = "https://api.frankfurter.dev/v2/rates"
TIMEOUT_SECONDS = 5


class RateServiceError(Exception):
    """Raised when a rate can't be found: the API failed and nothing is cached."""


class UnknownCurrencyError(RateServiceError):
    """Raised when the API says a currency code doesn't exist (HTTP 422)."""


def get_rate(base, quote, on_date):
    """Return the rate for 1 unit of base in quote on on_date ("YYYY-MM-DD")."""
    base = base.upper()
    quote = quote.upper()
    on_date = str(on_date)

    if base == quote:
        return 1.0                      # same currency: nothing to convert

    cached = _read_cache(base, quote, on_date)
    if cached is not None:
        return cached                   # cache hit: no API call needed

    rate = _fetch_rate(base, quote, on_date)
    _save_cache(base, quote, on_date, rate)
    return rate


def last_cached_rate(base, quote):
    """Return the most recent cached rate for this pair, or None if there is none."""
    row = get_db().execute(
        "SELECT rate FROM rate_cache WHERE base = ? AND quote = ? "
        "ORDER BY rate_date DESC LIMIT 1",
        (base.upper(), quote.upper()),
    ).fetchone()
    return row["rate"] if row else None


def get_history(base, quote, days):
    """Return daily rates for the last `days` days, oldest first.

    Example: get_history("USD", "JPY", 30)
        -> [{"date": "2026-10-31", "rate": 159.12}, ..., {"date": "2026-11-30", ...}]
    """
    base = base.upper()
    quote = quote.upper()
    if base == quote:
        return []                       # nothing to chart for USD -> USD

    end = date.today()
    start = end - timedelta(days=days)
    try:
        history = _fetch_history(base, quote, start.isoformat(), end.isoformat())
    except UnknownCurrencyError:
        raise                           # bad code: no point checking the cache
    except RateServiceError:
        # API down: use whatever days we saved earlier for this range
        history = _read_cached_history(base, quote, start.isoformat(), end.isoformat())
        if not history:
            raise
        return history

    _save_history(base, quote, history)
    return history


# ---------------------------------------------------------------------------
# Helpers (the leading underscore means "only used inside this file")
# ---------------------------------------------------------------------------

def _fetch_rate(base, quote, on_date):
    """Call Frankfurter. Retries once on a timeout or connection error."""
    url = f"{API_URL}/{base}/{quote}"
    last_error = None

    for attempt in range(2):            # first try + 1 retry
        try:
            response = requests.get(url, params={"date": on_date},
                                    timeout=TIMEOUT_SECONDS)
        except (requests.Timeout, requests.ConnectionError) as error:
            last_error = error
            continue                    # network problem: try once more

        if response.status_code == 422:
            # The API doesn't know one of the codes: the user's input is wrong
            raise UnknownCurrencyError(f"Unknown currency: {base} or {quote}")
        if response.status_code != 200:
            # Any other error status: retrying won't help
            raise RateServiceError(
                f"Rate service returned {response.status_code} for {base} to {quote}"
            )
        # The API answered with 200, but the body might still be wrong.
        # Turn any bad-body problem into RateServiceError so the route's
        # fallback (last cached rate, or a 503) still kicks in.
        try:
            return float(response.json()["rate"])
        except (ValueError, KeyError, TypeError):
            raise RateServiceError(
                f"Rate service sent an unexpected response for {base} to {quote}"
            )

    raise RateServiceError(f"Rate service unreachable: {last_error}")


def _read_cache(base, quote, on_date):
    """Return the cached rate for this pair and date, or None."""
    row = get_db().execute(
        "SELECT rate FROM rate_cache WHERE base = ? AND quote = ? AND rate_date = ?",
        (base, quote, on_date),
    ).fetchone()
    return row["rate"] if row else None


def _save_cache(base, quote, on_date, rate):
    """Save a rate so the next lookup for this pair and date skips the API."""
    db = get_db()
    db.execute(
        "INSERT OR REPLACE INTO rate_cache (base, quote, rate_date, rate, fetched_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (base, quote, on_date, rate, datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()


def _fetch_history(base, quote, start, end):
    """Call Frankfurter for a date range. Same retry rules as _fetch_rate."""
    params = {"from": start, "to": end, "base": base, "quotes": quote}
    last_error = None

    for attempt in range(2):            # first try + 1 retry
        try:
            response = requests.get(HISTORY_URL, params=params,
                                    timeout=TIMEOUT_SECONDS)
        except (requests.Timeout, requests.ConnectionError) as error:
            last_error = error
            continue

        if response.status_code == 422:
            raise UnknownCurrencyError(f"Unknown currency: {base} or {quote}")
        if response.status_code != 200:
            raise RateServiceError(
                f"Rate service returned {response.status_code} for {base} to {quote}"
            )
        # The body is a list like [{"date": "...", "rate": 0.0062}, ...]
        try:
            history = [{"date": item["date"], "rate": float(item["rate"])}
                       for item in response.json()]
        except (ValueError, KeyError, TypeError):
            raise RateServiceError(
                f"Rate service sent an unexpected history for {base} to {quote}"
            )
        # Oldest first, so history[-1] is always the latest day.
        # ISO dates like "2026-12-01" sort correctly as plain text.
        history.sort(key=lambda point: point["date"])
        return history

    raise RateServiceError(f"Rate service unreachable: {last_error}")


def _read_cached_history(base, quote, start, end):
    """Return the cached days for this pair between start and end, oldest first."""
    rows = get_db().execute(
        "SELECT rate_date, rate FROM rate_cache "
        "WHERE base = ? AND quote = ? AND rate_date BETWEEN ? AND ? "
        "ORDER BY rate_date",
        (base, quote, start, end),
    ).fetchall()
    return [{"date": row["rate_date"], "rate": row["rate"]} for row in rows]


def _save_history(base, quote, history):
    """Save every day of a history in one transaction (one commit, not 30)."""
    db = get_db()
    fetched_at = datetime.now().isoformat(timespec="seconds")
    for point in history:
        db.execute(
            "INSERT OR REPLACE INTO rate_cache (base, quote, rate_date, rate, fetched_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (base, quote, point["date"], point["rate"], fetched_at),
        )
    db.commit()
