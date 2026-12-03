"""Tiny, dependency-free .env loader for the standalone scripts.

The app itself reads os.environ directly (standard for Flask in production).
These helper scripts are run by hand during local setup, so for convenience they
also load a local `.env` if present — without pulling in python-dotenv.
Values already in the environment win over the file.
"""

from __future__ import annotations

import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_dotenv() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for raw in env_path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def require_database_url() -> str:
    load_dotenv()
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit(
            "DATABASE_URL is not set. Copy .env.example to .env and set it, "
            "or export DATABASE_URL in your shell."
        )
    return url
