"""
services/exchange_signal.py - "is today a good day to buy currency?"
Owner: Rommel

Functions other modules can call:
    signal_from_history(base, quote, history) -> dict
        The calculation only, on a history you already have
        (list of {"date", "rate"}, oldest first). No API call.
    exchange_signal(base, quote) -> dict
        {"signal": str, "today_rate": float, "avg_30d": float,
         "z_score": float, "reason": str}
        base is the currency you pay with (the trip's home currency),
        quote is the one you're buying. The rate is quote per 1 base,
        so a higher rate means more foreign money per home unit.
        Raises RateServiceError if no history is available at all
        (the route turns that into 503).

Method (proposal Section 05):
    history = the last 30 days (Frankfurter v2 has a rate for every day)
    fewer than 20 data points -> "Not enough data" (route returns 422)
    z = (today_rate - mean_30d) / std_dev_30d      (std_dev 0 -> z = 0)
    z >= 0.5  -> "Favorable"   (more foreign currency per home unit than usual)
    z <= -0.5 -> "Unfavorable"
    otherwise -> "Neutral"
"""

import statistics

from services.rates import get_history

WINDOW_DAYS = 30        # how far back the "usual" rate is measured
MIN_POINTS = 20         # fewer than this and the average isn't trustworthy
THRESHOLD = 0.5         # how many standard deviations counts as unusual


def exchange_signal(base, quote):
    """Fetch the last 30 days and return the signal (one API call)."""
    history = get_history(base, quote, WINDOW_DAYS)
    return signal_from_history(base, quote, history)


def signal_from_history(base, quote, history):
    """Compare the latest rate in history with the 30-day average."""
    base = base.upper()
    quote = quote.upper()
    rates = [point["rate"] for point in history][-WINDOW_DAYS:]

    if len(rates) < MIN_POINTS:
        return {
            "signal": "Not enough data",
            "today_rate": rates[-1] if rates else None,
            "avg_30d": None,
            "z_score": None,
            "reason": f"Only {len(rates)} days of rates for {base} to {quote}; "
                      f"at least {MIN_POINTS} are needed.",
        }

    today_rate = rates[-1]                      # most recent day
    avg = statistics.mean(rates)
    std_dev = statistics.stdev(rates)           # sample standard deviation
    z = 0.0 if std_dev == 0 else (today_rate - avg) / std_dev

    if z >= THRESHOLD:
        signal = "Favorable"
        reason = (f"Today's rate is {z:.1f} standard deviations above the "
                  f"30-day average: you get more {quote} per {base} than usual.")
    elif z <= -THRESHOLD:
        signal = "Unfavorable"
        reason = (f"Today's rate is {abs(z):.1f} standard deviations below the "
                  f"30-day average: you get less {quote} per {base} than usual.")
    else:
        signal = "Neutral"
        reason = f"Today's rate is close to the 30-day average for {base} to {quote}."

    return {
        "signal": signal,
        "today_rate": today_rate,
        "avg_30d": round(avg, 6),
        "z_score": round(z, 2),
        "reason": reason,
    }
