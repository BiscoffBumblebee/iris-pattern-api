"""WSGI entrypoint.

Used by gunicorn in production (`gunicorn wsgi:app`) and importable in tests.
"""

from __future__ import annotations

from app import create_app

app = create_app()


if __name__ == "__main__":
    # Local convenience only. Production uses gunicorn (see README / Procfile).
    app.run(host="127.0.0.1", port=5000, debug=False)
