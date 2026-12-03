"""Admin write endpoints: auth, create, edit, and the negative (no-write) path."""

from __future__ import annotations

import os

import psycopg

# Use whatever admin token is actually configured in the environment (conftest
# sets a deterministic default), so the happy-path auth always matches.
AUTH = {"Authorization": f"Bearer {os.environ['ADMIN_API_TOKEN']}"}

NEW_PATTERN = {
    "framework_key": "fog",
    "name": "A brand new draft pattern",
    "description": "A description authored by an admin for testing.",
    "reflection": "A non-verdict reflection prompt.",
}


def _pattern_count() -> int:
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        row = conn.execute("SELECT count(*) FROM patterns").fetchone()
    return row[0]


# --- Negative tests: unauthenticated / wrong token must 401 and never write ---


def test_post_without_token_is_401_and_no_write(client, db):
    before = _pattern_count()
    resp = client.post("/admin/patterns", json=NEW_PATTERN)
    assert resp.status_code == 401
    assert resp.get_json()["status"] == 401
    assert _pattern_count() == before  # nothing was written


def test_post_with_wrong_token_is_401_and_no_write(client, db):
    before = _pattern_count()
    resp = client.post(
        "/admin/patterns",
        json=NEW_PATTERN,
        headers={"Authorization": "Bearer not-the-real-token"},
    )
    assert resp.status_code == 401
    assert _pattern_count() == before


def test_patch_without_token_is_401(client, db):
    resp = client.patch("/admin/patterns/1", json={"is_published": False})
    assert resp.status_code == 401


# --- Happy path: authenticated create + edit ---


def test_post_creates_unpublished_pattern(client, db):
    resp = client.post("/admin/patterns", json=NEW_PATTERN, headers=AUTH)
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["is_published"] is False  # starts as a draft
    assert body["framework_key"] == "fog"
    new_id = body["id"]

    # A draft is invisible on the public routes until published.
    listed = client.get("/patterns").get_json()
    assert new_id not in {p["id"] for p in listed}
    assert client.get(f"/patterns/{new_id}").status_code == 404


def test_patch_publishes_a_draft(client, db):
    new_id = client.post("/admin/patterns", json=NEW_PATTERN, headers=AUTH).get_json()["id"]
    assert client.get(f"/patterns/{new_id}").status_code == 404

    resp = client.patch(
        f"/admin/patterns/{new_id}", json={"is_published": True}, headers=AUTH
    )
    assert resp.status_code == 200
    assert resp.get_json()["is_published"] is True

    # Now visible publicly.
    assert client.get(f"/patterns/{new_id}").status_code == 200


def test_patch_missing_pattern_is_404(client, db):
    resp = client.patch("/admin/patterns/999999", json={"is_published": True}, headers=AUTH)
    assert resp.status_code == 404


def test_post_missing_fields_is_400(client, db):
    resp = client.post("/admin/patterns", json={"name": "only a name"}, headers=AUTH)
    assert resp.status_code == 400


def test_post_unknown_framework_is_400(client, db):
    bad = {**NEW_PATTERN, "framework_key": "no_such_framework"}
    resp = client.post("/admin/patterns", json=bad, headers=AUTH)
    assert resp.status_code == 400
