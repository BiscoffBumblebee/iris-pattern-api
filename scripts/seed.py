"""Load seed.sql into the database named by DATABASE_URL.

Idempotent (seed.sql uses ON CONFLICT), so it is safe to re-run. Requires the
schema to exist first (run scripts/init_db.py).

    python scripts/seed.py
"""

from __future__ import annotations

import pathlib

import psycopg

from _env import ROOT, require_database_url


def main() -> None:
    url = require_database_url()
    seed = (pathlib.Path(ROOT) / "seed.sql").read_text()
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(seed)
        row = conn.execute("SELECT count(*) AS n FROM patterns").fetchone()
    count = row[0] if row else 0
    print(f"Seed loaded. patterns table now has {count} rows.")


if __name__ == "__main__":
    main()
