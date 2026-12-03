"""Admin write endpoints (bearer-token authenticated).

Create and edit patterns. No user-entry content is involved: these fields are
public pattern *content*, authored by an admin (ADR-0001). New patterns start
unpublished so content can be reviewed before it appears on the public routes.
"""

from __future__ import annotations

from typing import Any

from flask import Blueprint, jsonify, request
from psycopg import errors as pg_errors

from app.auth import require_admin
from app.db import cursor, fetch_one
from app.errors import ApiError
from app.serializers import pattern_to_dict

bp = Blueprint("admin", __name__)

# Columns a client may set/update. Used both to validate input and to build the
# UPDATE statement — column names therefore come only from this fixed set, never
# from raw request keys, so there is no SQL-injection surface in the SET clause.
_TEXT_FIELDS = ("name", "description", "reflection")
_UPDATABLE = (*_TEXT_FIELDS, "is_published")

_RETURNING = """
    RETURNING id, framework_id, name, description, reflection, is_published,
              created_at, updated_at,
              (SELECT key FROM frameworks WHERE id = patterns.framework_id)
                  AS framework_key
"""


def _json_object() -> dict[str, Any]:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError(400, "Request body must be a JSON object.")
    return data


def _require_non_empty_str(data: dict[str, Any], field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ApiError(400, f"Field {field!r} is required and must be a non-empty string.")
    return value.strip()


@bp.post("/admin/patterns")
@require_admin
def create_pattern():
    data = _json_object()
    name = _require_non_empty_str(data, "name")
    description = _require_non_empty_str(data, "description")
    reflection = _require_non_empty_str(data, "reflection")
    framework_key = _require_non_empty_str(data, "framework_key")

    is_published = data.get("is_published", False)
    if not isinstance(is_published, bool):
        raise ApiError(400, "Field 'is_published' must be a boolean.")

    framework = fetch_one("SELECT id FROM frameworks WHERE key = %s", (framework_key,))
    if framework is None:
        raise ApiError(400, f"Unknown framework_key: {framework_key!r}.")

    try:
        with cursor() as cur:
            cur.execute(
                "INSERT INTO patterns "
                "(framework_id, name, description, reflection, is_published) "
                "VALUES (%s, %s, %s, %s, %s)" + _RETURNING,
                (framework["id"], name, description, reflection, is_published),
            )
            row = cur.fetchone()
    except pg_errors.UniqueViolation:
        raise ApiError(
            409, "A pattern with this name already exists in this framework."
        ) from None

    return jsonify(pattern_to_dict(row)), 201


@bp.patch("/admin/patterns/<int:pattern_id>")
@require_admin
def update_pattern(pattern_id: int):
    data = _json_object()

    updates: dict[str, Any] = {k: data[k] for k in _UPDATABLE if k in data}
    if not updates:
        raise ApiError(
            400, "Provide at least one of: name, description, reflection, is_published."
        )

    for field in _TEXT_FIELDS:
        if field in updates:
            if not isinstance(updates[field], str) or not updates[field].strip():
                raise ApiError(400, f"Field {field!r} must be a non-empty string.")
            updates[field] = updates[field].strip()

    if "is_published" in updates and not isinstance(updates["is_published"], bool):
        raise ApiError(400, "Field 'is_published' must be a boolean.")

    # Column names come from the fixed _UPDATABLE set (keys were filtered against
    # it above); values are bound parameters. No user string reaches the SQL.
    set_clause = ", ".join(f"{col} = %s" for col in updates) + ", updated_at = now()"
    params = [*updates.values(), pattern_id]

    with cursor() as cur:
        cur.execute(
            f"UPDATE patterns SET {set_clause} WHERE id = %s" + _RETURNING,
            params,
        )
        row = cur.fetchone()

    if row is None:
        raise ApiError(404, "Pattern not found.")

    return jsonify(pattern_to_dict(row)), 200
