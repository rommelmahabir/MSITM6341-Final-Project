"""
tests/test_smoke.py - quick checks that the app starts and responds
Owner: Rejin

Run from the project folder:
    python -m pytest
"""


def test_home_page_loads(client):
    """The home page should load without errors (status 200)."""
    response = client.get("/")
    assert response.status_code == 200


def test_health_returns_ok(client):
    """The /api/health route should return status 200 and {"status": "ok"}."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}