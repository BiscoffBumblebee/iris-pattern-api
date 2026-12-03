"""Database access: a small psycopg (v3) connection pool and query helpers.

Raw, parameterised SQL only — no ORM (ADR-0002). Every query binds its
parameters; values are never interpolated into SQL strings, so there is no SQL
injection surface.

A single lazily-opened pool is shared by the process. `dict_row` makes every row
a plain dict, which the routes serialise straight to JSON.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Any

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import config

_pool: ConnectionPool | None = None


def get_pool() -> ConnectionPool:
    """Return the shared connection pool, opening it on first use."""
    global _pool
    if _pool is None:
        url = config.database_url
        if not url:
            raise RuntimeError(
                "DATABASE_URL is not set. Copy .env.example to .env and set it."
            )
        _pool = ConnectionPool(
            conninfo=url,
            min_size=1,
            max_size=5,
            kwargs={"row_factory": dict_row},
            open=True,
        )
    return _pool


def close_pool() -> None:
    """Close the pool (used by tests for a clean teardown)."""
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


@contextmanager
def cursor() -> Iterator[Any]:
    """Yield a cursor on a pooled connection.

    The pool commits the connection on clean exit and rolls it back if the block
    raises, so callers do not manage transactions by hand.
    """
    pool = get_pool()
    with pool.connection() as conn, conn.cursor() as cur:
        yield cur


def fetch_all(sql: str, params: Sequence[Any] | None = None) -> list[dict[str, Any]]:
    with cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def fetch_one(sql: str, params: Sequence[Any] | None = None) -> dict[str, Any] | None:
    with cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()
