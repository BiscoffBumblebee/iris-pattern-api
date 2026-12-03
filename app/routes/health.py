"""Liveness endpoint.

`GET /health` is a pure liveness check: it reports that the process is up and
serving. It deliberately does NOT touch the database, so a database outage does
not make the app look dead to a load balancer. (A readiness/DB check could be a
separate endpoint if ever needed; it is not part of this MVP.)
"""

from __future__ import annotations

from flask import Blueprint, jsonify

bp = Blueprint("health", __name__)


@bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200
