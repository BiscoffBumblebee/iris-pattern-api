"""Apply schema.sql to the database named by DATABASE_URL.

Idempotent (schema.sql uses IF NOT EXISTS), so it is safe to re-run.

    python scripts/init_db.py
"""

from __future__ import annotations

import pathlib

import psycopg

from _env import ROOT, require_database_url


def main() -> None:
    url = require_database_url()
    schema = (pathlib.Path(ROOT) / "schema.sql").read_text()
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(schema)
    print("Schema applied.")


if __name__ == "__main__":
    main()
