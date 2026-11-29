"""
routes/api.py - JSON API routes (Flask Blueprint)
Owner: Rajendra

Registered in app.py with url_prefix="/api", so "/convert" here
becomes "/api/convert" in the browser.

Planned routes (proposal Section 04):
    GET /api/convert                amount, from, to
    GET /api/rates/history          base, quote, days (7-365)
    GET /api/signal                 base, quote
    GET /api/trips/<id>/summary     trip ID

The /health route below is a quick "is the app alive?" check.
"""

import math

from flask import Blueprint, jsonify, request

api_bp = Blueprint("api", __name__)


@api_bp.route("/health")
def health():
    """Return a simple JSON status. Visit /api/health to test."""
    return jsonify({"status": "ok"})


# ---------------------------------------------------------------------------
# /api/convert
# ---------------------------------------------------------------------------

def check_amount(text):
    """Turn the amount text into a float.

    Returns (amount, error). Exactly one of them is None.
    """
    if text == "":
        return None, "amount is required"
    try:
        amount = float(text)
    except ValueError:
        return None, "amount must be a number"
    # float() also accepts "nan" and "inf", which are not real amounts
    if not math.isfinite(amount):
        return None, "amount must be a number"
    if amount <= 0:
        return None, "amount must be greater than 0"
    return amount, None


def check_currency(code, field_name):
    """Return an error message if code isn't a 3-letter code, else None."""
    if code == "":
        return f"{field_name} is required"
    if len(code) != 3 or not code.isalpha():
        return f"{field_name} must be a 3-letter currency code, like USD"
    return None


@api_bp.route("/convert")
def convert():
    """Validate amount, from and to. Example: /api/convert?amount=100&from=USD&to=EUR

    Part 1 (this version): check the inputs; return 400 with every
    problem found, or 200 with the cleaned-up values.
    Part 2 (next): look up the rate and return the converted result.
    """
    # 1. Read the query string. .get() returns "" instead of crashing
    #    when a parameter is missing. "from" is a Python keyword, so the
    #    variable is called from_code.
    amount_text = request.args.get("amount", "").strip()
    from_code = request.args.get("from", "").strip().upper()
    to_code = request.args.get("to", "").strip().upper()

    # 2. Check each input and collect every problem
    errors = []

    amount, amount_error = check_amount(amount_text)
    if amount_error:
        errors.append(amount_error)

    from_error = check_currency(from_code, "from")
    if from_error:
        errors.append(from_error)

    to_error = check_currency(to_code, "to")
    if to_error:
        errors.append(to_error)

    # 3. Any problem: 400 Bad Request, listing all of them
    if errors:
        return jsonify({"errors": errors}), 400

    # 4. All good. Part 2 replaces this with the real conversion.
    return jsonify({
        "amount": amount,
        "from": from_code,
        "to": to_code,
        "note": "Inputs are valid. Conversion is added in Part 2.",
    })