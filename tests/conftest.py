"""Test setup: uses the real PostgreSQL and Redis given by DATABASE_URL and REDIS_URL."""

import pytest

from app import create_app
from app import db as app_db
from app.cache import get_redis


@pytest.fixture
def app():
    app = create_app({"TESTING": True})
    with app.app_context():
        app_db.get_db().execute("TRUNCATE notes RESTART IDENTITY")
        get_redis().flushdb()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()
