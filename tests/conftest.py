"""Shared pytest fixtures.

- `client` — Flask test client (no DB needed for liveness).
- `db` — resets the test database to a known seeded state before each test that
  asks for it. Skips cleanly if DATABASE_URL is not set, so the DB-less tests
  still run locally; CI always sets DATABASE_URL (a Postgres service container).

The admin token used by tests is fixed here so auth tests are deterministic.
"""

from __future__ import annotations

import os
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST_ADMIN_TOKEN = "test-admin-token-ci"

# Make the admin token deterministic for tests without overriding a value the
# CI environment already set to the same purpose.
os.environ.setdefault("ADMIN_API_TOKEN", TEST_ADMIN_TOKEN)


@pytest.fixture
def app():
    from app import create_app

    application = create_app()
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db():
    """Reset the database to schema + seed before the test. Skip if no DB."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.skip("DATABASE_URL not set; skipping database-backed test.")

    import psycopg
    from app.db import close_pool

    schema = (ROOT / "schema.sql").read_text()
    seed = (ROOT / "seed.sql").read_text()

    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(schema)
        conn.execute("TRUNCATE patterns, frameworks RESTART IDENTITY CASCADE")
        conn.execute(seed)

    # Start each test with a fresh pool bound to this DB state.
    close_pool()
    yield
    close_pool()
