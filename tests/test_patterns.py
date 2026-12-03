"""GET /patterns and GET /patterns/{id}."""

from __future__ import annotations


def test_list_returns_only_published(client, db):
    resp = client.get("/patterns")
    assert resp.status_code == 200
    rows = resp.get_json()
    assert len(rows) == 8
    assert all(r["is_published"] is True for r in rows)
    assert all(r["framework_key"] for r in rows)
    assert all(r["reflection"] for r in rows)


def test_filter_by_framework(client, db):
    resp = client.get("/patterns?framework=fog")
    assert resp.status_code == 200
    rows = resp.get_json()
    assert len(rows) == 3
    assert all(r["framework_key"] == "fog" for r in rows)


def test_filter_unknown_framework_is_404(client, db):
    resp = client.get("/patterns?framework=does_not_exist")
    assert resp.status_code == 404
    assert resp.get_json()["status"] == 404


def test_get_one_pattern(client, db):
    resp = client.get("/patterns/1")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["id"] == 1
    assert body["is_published"] is True


def test_get_missing_pattern_is_404(client, db):
    resp = client.get("/patterns/999999")
    assert resp.status_code == 404
    assert resp.get_json()["status"] == 404
