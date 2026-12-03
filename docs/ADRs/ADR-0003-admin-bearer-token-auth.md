# ADR-0003 — Admin auth: a single bearer token over an env var

- **Status:** Accepted (2026-12-02)
- **Supersedes:** —
- **Superseded by:** —

## Context

The service needs a way to add and edit patterns (`POST`/`PATCH /admin/*`)
without opening those writes to the public. The public read routes stay open;
only the write path needs protecting.

There is exactly one writer: the maintainer (Lucy), curating a small library of
public educational content. There are no end-user accounts — by design, this
service holds nothing about any individual (ADR-0001), so it has no user
identities to authenticate in the first place. Full user auth (sessions,
password hashing, OAuth, roles) would be a large amount of machinery for a
single trusted operator and a read-mostly content library.

## Decision

Protect every `/admin/*` route with a **single shared bearer token**, compared
against the `ADMIN_API_TOKEN` environment variable:

- Clients send `Authorization: Bearer <token>`.
- The token is compared in **constant time** (`hmac.compare_digest`) to avoid
  leaking it via timing.
- The check **fails closed**: if `ADMIN_API_TOKEN` is unset, or the header is
  missing or wrong, the request is rejected with `401` and the write never runs.
- The token is a secret: it lives only in the environment (`.env`, git-ignored;
  the host's secret store in production), never in the repo.

## Status

Accepted for this portfolio-scale service. See "what production would need"
below for the honest upgrade path.

## Consequences

**Positive**
- Tiny, legible, and correct for one operator: a few lines, no user tables, no
  session store, no password handling.
- Enforced by an automated negative test (unauthenticated and wrong-token writes
  return `401` and leave the database unchanged), so the guarantee is checked in
  CI, not just asserted here.

**Negative / trade-offs — and what production would need instead**
- **One shared secret, no per-user identity.** There is no way to tell *who*
  made a change or to revoke one person without rotating the token for everyone.
  Production would use real accounts/service identities with per-principal keys.
- **No rotation or expiry built in.** Rotating the token is a manual env change.
  Production would use short-lived, rotatable credentials (e.g. OIDC/JWT with
  expiry, or a managed secret with automatic rotation).
- **No authorization granularity.** The token is all-or-nothing. Production would
  separate roles (e.g. author vs publisher) if the editorial workflow needed it.
- **No rate limiting or audit log** on the admin path here. Production would add
  both (and an audit log would itself have to respect ADR-0001 — recording *who
  changed which pattern*, never any user content).
- **Transport security is assumed.** A bearer token is only safe over TLS; the
  deploy target must terminate HTTPS (the chosen hosts do — ADR-0004).

These limits are acceptable for a single-maintainer content library and are
recorded here so they are a conscious, defensible choice rather than an
oversight.
