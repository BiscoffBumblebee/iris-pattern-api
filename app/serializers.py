"""Row -> JSON-serialisable dict helpers.

Keeps timestamp formatting (ISO 8601) and field selection in one place, shared
by the read routes and the admin routes.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any


def _iso(value: Any) -> Any:
    return value.isoformat() if isinstance(value, datetime) else value


def framework_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "key": row["key"],
        "name": row["name"],
        "description": row["description"],
    }


def pattern_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "framework_id": row["framework_id"],
        "framework_key": row.get("framework_key"),
        "name": row["name"],
        "description": row["description"],
        "reflection": row["reflection"],
        "is_published": row["is_published"],
        "created_at": _iso(row.get("created_at")),
        "updated_at": _iso(row.get("updated_at")),
    }
