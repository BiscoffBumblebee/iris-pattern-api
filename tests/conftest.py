"""Shared pytest fixtures.

Phase 0 provides only the Flask test client (no database needed for liveness).
Later phases add database fixtures in this file.
"""

from __future__ import annotations

import pytest

from app import create_app


@pytest.fixture
def app():
    application = create_app()
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    return app.test_client()
