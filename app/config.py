"""Configuration loaded from environment variables only (never from committed files).

Mirrors Iris: secrets live in the environment; `.env.example` is committed, real
`.env` is git-ignored. Nothing here has a secret default.
"""

from __future__ import annotations

import os


class Config:
    """Reads config from the process environment.

    `DATABASE_URL` and `ADMIN_API_TOKEN` are required for the data and admin
    paths respectively; they are read lazily (as properties) so that the
    liveness endpoint and the test harness can import the app without them.
    """

    @property
    def database_url(self) -> str | None:
        return os.environ.get("DATABASE_URL")

    @property
    def admin_api_token(self) -> str | None:
        return os.environ.get("ADMIN_API_TOKEN")

    @property
    def flask_env(self) -> str:
        return os.environ.get("FLASK_ENV", "production")


config = Config()
