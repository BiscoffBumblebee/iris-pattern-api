"""Public read endpoints for patterns.

Only *published* patterns are ever returned on these public routes. Drafts
(`is_published = false`) are invisible here and are reachable only via the
authenticated admin routes.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.db import fetch_all, fetch_one
from app.errors import ApiError
from app.serializers import pattern_to_dict

bp = Blueprint("patterns", __name__)

_SELECT = """
    SELECT p.id, p.framework_id, f.key AS framework_key, p.name,
           p.description, p.reflection, p.is_published,
           p.created_at, p.updated_at
    FROM patterns p
    JOIN frameworks f ON f.id = p.framework_id
"""


@bp.get("/patterns")
def list_patterns():
    framework = request.args.get("framework")

    if framework is not None:
        # Distinguish "unknown framework" (404) from "known framework with no
        # published patterns" (empty 200). Never fabricate either way.
        exists = fetch_one(
            "SELECT 1 FROM frameworks WHERE key = %s", (framework,)
        )
        if exists is None:
            raise ApiError(404, f"Unknown framework: {framework!r}.")
        rows = fetch_all(
            _SELECT + " WHERE p.is_published = TRUE AND f.key = %s ORDER BY p.id",
            (framework,),
        )
    else:
        rows = fetch_all(
            _SELECT + " WHERE p.is_published = TRUE ORDER BY p.id"
        )

    return jsonify([pattern_to_dict(r) for r in rows]), 200


@bp.get("/patterns/<int:pattern_id>")
def get_pattern(pattern_id: int):
    row = fetch_one(
        _SELECT + " WHERE p.id = %s AND p.is_published = TRUE",
        (pattern_id,),
    )
    if row is None:
        # Missing, or exists but unpublished — both are a 404 on the public API.
        raise ApiError(404, "Pattern not found.")
    return jsonify(pattern_to_dict(row)), 200
