# ADR-0004 — Hosting on a free tier: Neon (Postgres) + Render (app)

- **Status:** Proposed (2026-12-02) — pending account confirmation before deploy
- **Supersedes:** —
- **Superseded by:** —

## Context

The service must be reachable at a public URL on a **free tier** (it is a
portfolio artefact, not a funded product), and it should stay live for a long
time so it can be shown in interviews. Two candidate shapes were considered:

1. **Render for both** app and Postgres. Simplest (one provider, one dashboard),
   but Render's **free PostgreSQL is deleted after ~30 days**, which is wrong for
   something meant to stay up.
2. **Neon (Postgres) + Render (app).** Neon's free tier is **persistent** (no
   30-day expiry) and is purpose-built Postgres with a generous free allowance;
   Render's free **web service** (not its free DB) persists, just spinning down
   after inactivity and cold-starting on the next request.

A persistent database matters more here than a single dashboard.

## Decision

- **Database:** **Neon** free tier — its own PostgreSQL instance (satisfies
  ADR-0002's "independent Postgres, not Supabase").
- **App:** **Render** free web service, deployed from this repo via the committed
  `render.yaml` (Infrastructure-as-Code: the service definition is reviewable and
  reproducible, not click-ops). Render terminates HTTPS, which ADR-0003's bearer
  token requires.
- Secrets (`DATABASE_URL` pointing at Neon, `ADMIN_API_TOKEN`) are set in
  Render's dashboard as un-synced env vars — never committed.
- `healthCheckPath: /health` lets the platform check liveness without touching
  the database.

Both are free, widely used, and require no card for the free tier. This keeps to
the "free / open-source-friendly" preference while using managed hosting (the
app code itself stays provider-agnostic — plain Flask + a `DATABASE_URL`).

## Status

**Proposed, not yet deployed.** Deploying creates accounts/resources under
Lucy's own Neon, Render, and GitHub logins, which only she should authorise. The
deploy config is committed and ready; the live URL and the final "Accepted"
status are filled in once she confirms the accounts and the first deploy is
green.

## Consequences

**Positive**
- Persistent database; a stable public URL to demonstrate.
- `render.yaml` makes the deployment reproducible and reviewable.
- The app stays portable: it depends only on `DATABASE_URL` and an env token, so
  moving to Fly.io, Railway, a VPS, or a container platform later is a config
  change, not a rewrite.

**Negative / trade-offs**
- Render's free web service **cold-starts** after idle — the first request after
  a quiet spell is slow. Fine for a demo; a paid plan or a cheap always-on host
  removes it.
- Two providers means two dashboards and two sets of credentials to manage.
- Free-tier limits (Neon storage/compute, Render hours) are ample for this but
  are not production SLAs. Recorded so the ceiling is a known, conscious choice.
