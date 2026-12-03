# Iris Pattern API

A small **Flask + PostgreSQL** HTTP API that serves the **public pattern
library** behind [Iris](https://github.com/) — the library of abuse *patterns*,
each traced to a named framework, reframed for a non-romantic friendship
context.

This is a **standalone portfolio/skills artefact**, not part of the Iris
product. It rebuilds only the public, non-sensitive half of Iris in a
Python/Flask/Postgres backend.

> ### The one rule that defines this service
> **It never stores user entries.** No `entries` table exists, and no endpoint
> accepts or logs a user's written reflection. The server holds only public
> pattern/framework content. This is inherited from Iris's device-local rule and
> is recorded as the flagship decision in
> [`docs/ADRs/ADR-0001-no-user-entries.md`](docs/ADRs/ADR-0001-no-user-entries.md).
> The test applied at every change: *"Does any user entry reach this server?"* —
> the answer must always be **no**.

---

## Endpoints

### Public (read)
| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Liveness check. Does not touch the database. |
| `GET` | `/frameworks` | List the frameworks. |
| `GET` | `/patterns` | List **published** patterns. Optional `?framework=<key>` filter. |
| `GET` | `/patterns/{id}` | Fetch one **published** pattern (404 if missing/unpublished). |

### Admin (write — bearer token required)
| Method | Path | Description |
|---|---|---|
| `POST` | `/admin/patterns` | Create a pattern (starts `is_published = false`). |
| `PATCH` | `/admin/patterns/{id}` | Edit / publish / unpublish a pattern. |

Admin routes require `Authorization: Bearer <ADMIN_API_TOKEN>`. Missing or wrong
token → `401`, and the write never happens. See
[`docs/ADRs/ADR-0003-admin-bearer-token-auth.md`](docs/ADRs/ADR-0003-admin-bearer-token-auth.md).

Every endpoint returns JSON, including errors (`{"error": "...", "status": n}`),
and handles its empty / not-found / error states explicitly.

---

## Running it locally

**Prerequisites:** Python 3.12+, a running PostgreSQL 14+ instance, and a way to
install Python packages (`pip` + `venv`, or [`uv`](https://docs.astral.sh/uv/)).

```bash
# 1. Install dependencies (choose one)
python -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
#   or:  uv venv && uv pip install -r requirements-dev.txt

# 2. Configure environment
cp .env.example .env
#   Edit .env: set DATABASE_URL to your Postgres instance and
#   ADMIN_API_TOKEN to a long random value:
#   python -c "import secrets; print(secrets.token_urlsafe(32))"

# 3. Create the schema and load seed data
#    (reads DATABASE_URL from the environment / .env)
python scripts/init_db.py           # applies schema.sql
python scripts/seed.py              # loads the real seed patterns

# 4. Run
export $(grep -v '^#' .env | xargs)   # load .env into the shell
flask --app wsgi run                   # dev server on http://127.0.0.1:5000
#   or production-style:  gunicorn wsgi:app --bind 127.0.0.1:5000
```

Quick check:

```bash
curl localhost:5000/health
curl localhost:5000/frameworks
curl "localhost:5000/patterns?framework=fog"
```

---

## Tests & lint

```bash
ruff check .        # lint
pytest              # test suite (needs DATABASE_URL pointing at a test DB)
```

The test suite covers at least: the framework filter on `/patterns`, a `404` on
a missing pattern, and a `401` (with no write) on an unauthenticated admin write.
CI runs `ruff` + `pytest` (against a Postgres service container) on every push —
see [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## The pattern content & its sources

Seed patterns are drawn from three established frameworks and reframed for a
friendship context, with a non-verdict reflection on each. The frameworks:

- **Power & Control Wheel** — Domestic Abuse Intervention Programs (the "Duluth
  Model"). <https://www.theduluthmodel.org/wheels/>
- **Coercive control** — Evan Stark, *Coercive Control: How Men Entrap Women in
  Personal Life* (Oxford University Press, 2007).
- **FOG — Fear, Obligation, Guilt** — Susan Forward, *Emotional Blackmail*
  (HarperCollins, 1997).

The tone is trauma-informed and non-alarming: patterns describe, they do not
diagnose, and no pattern delivers a verdict about any relationship.

---

## Architecture decisions

The *why* of this service lives in [`docs/ADRs/`](docs/ADRs/):

- **ADR-0001** — This service never stores user entries *(the flagship)*.
- **ADR-0002** — Stack: Flask + plain PostgreSQL, raw SQL, plain `schema.sql`.
- **ADR-0003** — Admin auth: single bearer token, and what production would need.
- **ADR-0004** — Hosting on a free tier.

---

## Deployment

<!-- Filled in Phase 3. -->
_Deploy target and live URL are added in Phase 3 (see ADR-0004)._
