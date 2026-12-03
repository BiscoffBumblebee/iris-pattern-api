"""Uniform JSON error responses.

Every endpoint returns JSON, including on error, so clients never have to parse
an HTML error page. Handlers here cover the not-found, method-not-allowed,
unauthorized, and unexpected-error states explicitly (the Iris acceptance
pattern: empty / not-found / error states are always handled, never left to a
default stack trace).
"""

from __future__ import annotations

import logging

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

log = logging.getLogger("iris_pattern_api")


class ApiError(Exception):
    """Raised by route code to return a controlled JSON error.

    `message` is safe to show to a client. It must never contain user-supplied
    free text echoed back, and callers must never put secrets in it.
    """

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def _json_error(status: int, message: str):
    return jsonify({"error": message, "status": status}), status


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ApiError)
    def _handle_api_error(exc: ApiError):
        return _json_error(exc.status, exc.message)

    @app.errorhandler(400)
    def _bad_request(_exc):
        return _json_error(400, "Bad request.")

    @app.errorhandler(401)
    def _unauthorized(_exc):
        return _json_error(401, "Unauthorized.")

    @app.errorhandler(404)
    def _not_found(_exc):
        return _json_error(404, "Not found.")

    @app.errorhandler(405)
    def _method_not_allowed(_exc):
        return _json_error(405, "Method not allowed.")

    @app.errorhandler(HTTPException)
    def _http_exception(exc: HTTPException):
        return _json_error(exc.code or 500, exc.name)

    @app.errorhandler(Exception)
    def _unexpected(exc: Exception):
        # Log the real error server-side; return a generic message to the client
        # so internal details (and anything in the exception text) never leak.
        log.exception("Unhandled error: %s", exc)
        return _json_error(500, "Internal server error.")
