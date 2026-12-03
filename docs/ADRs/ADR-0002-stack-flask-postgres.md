# ADR-0002 — Stack: Flask + plain PostgreSQL, raw SQL, plain `schema.sql`

- **Status:** Accepted (2026-12-02)
- **Supersedes:** —
- **Superseded by:** —

## Context

This is a portfolio/skills artefact. Its explicit purpose is to be an
**independent Python/Flask + PostgreSQL backend** that its author owns, can read,
debug, and defend — the backend half of the stack Iris's Supabase/Next.js front
end did not exercise. That goal shapes several small technology choices that
would otherwise be judgement calls. They are recorded together here.

Four open choices had to be made before coding (see the build hand-off §7):
web framework + database, ORM vs raw SQL, a migrations tool, and the hosting
target. Hosting is recorded separately in ADR-0004; the other three are here.

## Decision

- **Flask + plain PostgreSQL.** Flask because it is Alan's backend framework and
  keeps the app small and legible (a single app factory, a few blueprints).
  PostgreSQL as its **own** instance — deliberately **not** Supabase — so this
  service stands as an independent Postgres artefact rather than re-using Iris's
  managed backend. (Iris uses Supabase; the point of this build is to show the
  layer underneath a managed platform.)
- **Raw SQL via `psycopg` (v3), no ORM.** At two tables and ~six endpoints, an
  ORM (SQLAlchemy) would add a dependency and an abstraction layer without
  earning its keep. Raw parameterised SQL is smaller, fully legible, shows the
  author can write SQL directly, and makes injection defences explicit (all
  queries use bound parameters, never string interpolation).
- **Plain `schema.sql`, no migration framework.** At this size a single,
  reviewable `schema.sql` applied to a fresh database is clearer than Alembic or
  yoyo. Schema evolution, if it ever happened, would move to a real migration
  tool — noted as the upgrade path, not built now.

## Status

Accepted. Covers the framework/database, ORM, and migrations decisions from the
hand-off's open items. Hosting is ADR-0004.

## Consequences

**Positive**
- Minimal dependency surface (Flask, psycopg, gunicorn) — easy to audit, fast to
  install, nothing to explain away in an interview.
- Raw parameterised SQL keeps the data path transparent and the security story
  concrete (bound parameters everywhere).
- A newcomer can read the whole schema in one file and the whole app in a few.

**Negative / trade-offs**
- No ORM means hand-written mapping between rows and dicts. Acceptable at this
  size; it would grow tedious past a handful of tables.
- A plain `schema.sql` has no built-in versioning or rollback. For a read-mostly
  library with a tiny schema this is fine; a production service with evolving
  data would adopt Alembic (expand-and-contract migrations). Recorded as the
  known next step, not a hidden gap.
- Choosing Flask (not FastAPI) means no automatic request-body validation or
  OpenAPI schema; validation is done explicitly in the admin routes. This is a
  deliberate match to Alan's stack rather than the newest framework.
