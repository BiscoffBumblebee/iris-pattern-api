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
from app.routes.admin import bp as admin_bp
from app.routes.frameworks import bp as frameworks_bp
from app.routes.health import bp as health_bp
from app.routes.patterns import bp as patterns_bp


def create_app() -> Flask:
    app = Flask(__name__)

    register_error_handlers(app)
    app.register_blueprint(health_bp)
    app.register_blueprint(frameworks_bp)
    app.register_blueprint(patterns_bp)
    app.register_blueprint(admin_bp)

    return app
