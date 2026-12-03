"""Application factory for the Iris Pattern API.

A deliberately small Flask app. Phase 0 wires only liveness + JSON error
handling; later phases register the read and admin blueprints.

What this service stores: public pattern/framework content only.
What it must never store: user entries (what happened, how someone felt).
See docs/ADRs/ADR-0001-no-user-entries.md — that rule is the whole point.
"""

from __future__ import annotations

from flask import Flask

from app.errors import register_error_handlers
from app.routes.health import bp as health_bp


def create_app() -> Flask:
    app = Flask(__name__)

    register_error_handlers(app)
    app.register_blueprint(health_bp)

    return app
