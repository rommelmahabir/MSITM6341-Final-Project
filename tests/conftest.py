"""
tests/conftest.py - shared test setup (pytest "fixtures")
Owner: Rejin

pytest reads this file automatically before running any test in this folder.
Any test that lists "client" as a parameter gets a fresh test app with its
own empty database, so tests never touch the real trip_planner.db.
"""

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    """A test version of the app that uses a throwaway database file."""
    test_app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db"),
    })
    return test_app


@pytest.fixture
def client(app):
    """A pretend browser that sends requests to the test app."""
    return app.test_client()