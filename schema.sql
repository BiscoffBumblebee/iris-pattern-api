-- Iris Pattern API — database schema.
--
-- Two tables: public framework metadata and the public pattern library.
-- There is deliberately NO `entries` table and never will be (ADR-0001):
-- this service stores no user-written content of any kind.
--
-- Applied to a fresh database by scripts/init_db.py. Idempotent: safe to run
-- repeatedly (IF NOT EXISTS), so it doubles as a simple "ensure schema" step.

CREATE TABLE IF NOT EXISTS frameworks (
    id          SERIAL PRIMARY KEY,
    key         TEXT NOT NULL UNIQUE,          -- stable slug, e.g. 'fog'
    name        TEXT NOT NULL,                 -- human name, e.g. 'FOG — Fear, Obligation, Guilt'
    description TEXT NOT NULL                   -- one-paragraph plain-language description
);

CREATE TABLE IF NOT EXISTS patterns (
    id           SERIAL PRIMARY KEY,
    framework_id INTEGER NOT NULL REFERENCES frameworks (id) ON DELETE RESTRICT,
    name         TEXT NOT NULL,                -- plain-language name of the pattern
    description  TEXT NOT NULL,                -- the pattern, reframed for a friendship context
    reflection   TEXT NOT NULL,                -- the non-verdict "you might consider…" prompt
    is_published BOOLEAN NOT NULL DEFAULT FALSE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- A framework should not hold two patterns with the same name; this also
    -- lets the seed be re-run idempotently via ON CONFLICT.
    UNIQUE (framework_id, name)
);

-- Patterns are most often listed/filtered by framework and by published state.
CREATE INDEX IF NOT EXISTS idx_patterns_framework_id ON patterns (framework_id);
CREATE INDEX IF NOT EXISTS idx_patterns_is_published ON patterns (is_published);
