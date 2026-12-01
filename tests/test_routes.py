
"""
tests/test_routes.py - page and API route tests (issue #15, part 1)

Every test gets a fresh app with an empty database (conftest.py).
No test calls the real exchange-rate API.
"""

import routes.pages
from services.rates import RateServiceError, UnknownCurrencyError

GOOD_TRIP = {
    "name": "Tokyo",
    "home_currency": "usd",
    "budget": "3000",
    "start_date": "2026-11-20",
    "end_date": "2026-11-25",
}

GOOD_EXPENSE = {
    "amount": "5000",
    "currency": "jpy",
    "category": "Food",
    "expense_date": "2026-11-20",
}


def create_trip(client):
    """Helper: create the Tokyo trip."""
    return client.post("/trips", data=GOOD_TRIP)


# Trips

def test_create_trip_redirects_to_trip_page(client):
    response = create_trip(client)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/trips/1")


def test_trip_page_shows_the_trip(client):
    create_trip(client)
    response = client.get("/trips/1")
    assert response.status_code == 200
    assert b"Tokyo" in response.data
    assert b"3000.00 USD" in response.data


def test_create_trip_with_bad_input_returns_400(client):
    response = client.post("/trips", data={
        "name": "",
        "home_currency": "us",
        "budget": "-5",
        "start_date": "2026-12-10",
        "end_date": "2026-12-01",
    })
    assert response.status_code == 400
    assert b"Trip name is required" in response.data


def test_unknown_trip_returns_404(client):
    response = client.get("/trips/999")
    assert response.status_code == 404


# Expenses

def test_add_expense_converts_to_home_currency(client, monkeypatch):
    create_trip(client)
    monkeypatch.setattr(
        routes.pages, "get_rate",
        lambda base, quote, day: 0.0062745
    )
    response = client.post("/trips/1/expenses", data=GOOD_EXPENSE)
    assert response.status_code == 302
    page = client.get("/trips/1")
    assert b"31.37 USD" in page.data


def test_add_expense_with_bad_input_returns_400(client):
    create_trip(client)
    response = client.post("/trips/1/expenses", data={
        "amount": "0",
        "currency": "JP1",
        "category": "Spa",
        "expense_date": "2999-01-01",
    })
    assert response.status_code == 400


def test_unknown_currency_returns_400(client, monkeypatch):
    create_trip(client)

    def fake_get_rate(base, quote, day):
        raise UnknownCurrencyError("XYZ")

    monkeypatch.setattr(routes.pages, "get_rate", fake_get_rate)
    expense = dict(GOOD_EXPENSE, currency="XYZ")
    response = client.post("/trips/1/expenses", data=expense)
    assert response.status_code == 400
    assert b"Currency XYZ isn" in response.data


def test_api_down_uses_last_cached_rate(client, monkeypatch):
    create_trip(client)

    def fake_get_rate(base, quote, day):
        raise RateServiceError("API down")

    monkeypatch.setattr(routes.pages, "get_rate", fake_get_rate)
    monkeypatch.setattr(
        routes.pages, "last_cached_rate",
        lambda base, quote: 0.0063
    )
    response = client.post("/trips/1/expenses", data=GOOD_EXPENSE)
    assert response.status_code == 302
    page = client.get("/trips/1")
    assert b"31.50 USD" in page.data
    assert b"(cached rate)" in page.data


def test_api_down_and_nothing_cached_returns_503(client, monkeypatch):
    create_trip(client)

    def fake_get_rate(base, quote, day):
        raise RateServiceError("API down")

    monkeypatch.setattr(routes.pages, "get_rate", fake_get_rate)
    monkeypatch.setattr(
        routes.pages, "last_cached_rate",
        lambda base, quote: None
    )
    response = client.post("/trips/1/expenses", data=GOOD_EXPENSE)
    assert response.status_code == 503


def test_expense_on_unknown_trip_returns_404(client):
    response = client.post("/trips/999/expenses", data=GOOD_EXPENSE)
    assert response.status_code == 404


# /api/convert input checks

def test_convert_with_no_inputs_returns_400(client):
    response = client.get("/api/convert")
    assert response.status_code == 400
    assert len(response.get_json()["errors"]) == 3


def test_convert_with_bad_amount_returns_400(client):
    response = client.get("/api/convert?amount=abc&from=USD&to=EUR")
    assert response.status_code == 400
    assert response.get_json()["errors"] == ["amount must be a number"]
