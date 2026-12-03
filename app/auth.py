"""Admin authentication: a single bearer token compared to an env var.

Deliberately minimal (ADR-0003): no user accounts, one shared admin token in
`ADMIN_API_TOKEN`, sent as `Authorization: Bearer <token>`.

Fails closed:
- If `ADMIN_API_TOKEN` is unset, every admin request is rejected (401). The app
  never falls open to unauthenticated writes.
- The comparison is constant-time (`hmac.compare_digest`) to avoid leaking the
  token through timing.
"""

from __future__ import annotations

import hmac
from collections.abc import Callable
from functools import wraps
from typing import TypeVar

from flask import request

from app.config import config
from app.errors import ApiError

F = TypeVar("F", bound=Callable)


def _bearer_token(header: str) -> str | None:
    parts = header.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    return parts[1].strip() or None


def require_admin(fn: F) -> F:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        expected = config.admin_api_token
        provided = _bearer_token(request.headers.get("Authorization", ""))
        if not expected or not provided or not hmac.compare_digest(provided, expected):
            raise ApiError(401, "Unauthorized.")
        return fn(*args, **kwargs)

    return wrapper  # type: ignore[return-value]
