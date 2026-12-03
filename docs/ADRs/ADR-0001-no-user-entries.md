# ADR-0001 — This service never stores user entries

- **Status:** Accepted (2026-12-02)
- **Supersedes:** —
- **Superseded by:** —

## Context

The Iris project helps someone recognise emotional abuse in a non-romantic
relationship. Its defining rule (Iris `CLAUDE.md`, Iris ADR-0001) is
**device-local by default**: a user's *entries* — what happened, how they felt,
who it was about — never leave their device. Iris deliberately has **no
`entries` table**; the most sensitive data simply does not exist on any server.

This service (the Pattern Library API) is a separate, backend rebuild of only
the **public, non-sensitive half** of Iris: the library of abuse *patterns*,
each traced to a named framework. Because it is backed by its own server-side
PostgreSQL database — unlike the device-local Iris client — the device-local
rule is not automatic here. It has to be a deliberate, recorded design
constraint, or scope could quietly creep (e.g. "let users save a note against a
pattern") and recreate exactly the risk Iris exists to avoid.

The people this domain serves may be monitored by the person harming them. A
server-side record that a particular person read about "isolation" or "coercive
control" is itself dangerous. So the safest design is for the server to hold
**nothing about any individual** at all.

## Decision

This service stores **only public, non-identifying content** and nothing a user
writes:

- **It holds:** the pattern library (`patterns`), framework metadata
  (`frameworks`), and — only if the optional preferences feature is ever built —
  non-identifying settings keyed by an opaque, client-generated token (no email,
  no name, no account).
- **It must never hold:** a user's written reflection, journal entry, incident
  description, name, contact details, or anything about a specific relationship
  or person. **There is no `entries` table here, and one must never be added.**
- **No endpoint accepts or logs user entry content.** Request logging must never
  record request bodies for any route, and no route is permitted to take a
  free-text "entry" field.

**The device-local test** is applied at every change: *"Does any user entry
reach this server?"* The answer must always be **no**. A change that cannot pass
that test does not belong in this service.

## Status

Accepted. This is the flagship constraint of the service and the primary thing
it exists to demonstrate.

## Consequences

**Positive**
- The server cannot leak, be subpoenaed for, or be breached to reveal a user's
  entries, because it never holds them. This is privacy by *architecture*, not
  by policy.
- The data model stays tiny and the blast radius of any bug is small — the worst
  a compromise exposes is a library of public educational content.
- It demonstrates (the point of the build) an engineer who understands *why* a
  system is shaped this way, not just how to wire up CRUD.

**Negative / trade-offs**
- Features that would feel natural in a normal web app — "save this pattern,"
  "my history," "sync across devices" — are deliberately out of scope. That
  personal layer stays device-local in the Iris client, by design.
- "No entry content in logs" is a rule that must be actively honoured in code
  review and in any future logging/analytics work; it is not enforced by the
  database schema alone. The negative constraint is called out here so it is not
  forgotten.

**How this is enforced**
- No `entries` table in `schema.sql`; no route accepts an entry field.
- The error handler logs exception *types/messages*, never request bodies.
- Any future change touching storage or logging must re-run the device-local
  test above, and supersede this ADR (never silently erase it) if the boundary
  ever changes.
