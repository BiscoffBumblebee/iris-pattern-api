"""GET /frameworks."""

from __future__ import annotations


def test_list_frameworks(client, db):
    resp = client.get("/frameworks")
    assert resp.status_code == 200
    rows = resp.get_json()
    assert isinstance(rows, list)
    keys = {r["key"] for r in rows}
    assert keys == {"power_control_wheel", "coercive_control", "fog"}
    for r in rows:
        assert r["name"] and r["description"]
