"""Public read endpoint for frameworks."""

from __future__ import annotations

from flask import Blueprint, jsonify

from app.db import fetch_all
from app.serializers import framework_to_dict

bp = Blueprint("frameworks", __name__)


@bp.get("/frameworks")
def list_frameworks():
    rows = fetch_all(
        "SELECT id, key, name, description FROM frameworks ORDER BY id"
    )
    # Empty state is a valid 200 with an empty list, never an error.
    return jsonify([framework_to_dict(r) for r in rows]), 200
