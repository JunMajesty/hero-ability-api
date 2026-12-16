"""API-level tests. Each assertion targets behavior implemented in this fork."""

import uuid


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_list_all_heroes(client, db_env):
    r = client.get("/api/v1/hero/all")
    assert r.status_code == 200
    assert len(r.json()) == 3


def test_count_optimized_and_legacy_match(client):
    optimized = client.get("/api/v1/hero/count").json()
    legacy = client.get("/api/v1/hero/count?legacy=true").json()
    assert optimized["strategy"] == "sql-count-star"
    assert legacy["strategy"] == "fetch-all-then-count"
    assert optimized["count"] == legacy["count"] == 3


def test_get_hero_by_id(client):
    heroes = client.get("/api/v1/hero/all").json()
    hid = heroes[0]["id"]
    r = client.get(f"/api/v1/hero/{hid}")
    assert r.status_code == 200
    assert r.json()["id"] == hid


def test_get_missing_hero_returns_404(client):
    r = client.get(f"/api/v1/hero/{uuid.uuid4()}")
    assert r.status_code == 404


def test_get_hero_ability(client, db_env):
    ability_id = db_env[2]
    heroes = client.get("/api/v1/hero/all").json()
    hid = heroes[0]["id"]
    r = client.get(f"/api/v1/hero/{hid}/ability")
    assert r.status_code == 200
    assert r.json()["id"] == str(ability_id)


def test_create_and_delete_hero(client):
    r = client.post("/api/v1/hero", json={"name": "new-hero"})
    assert r.status_code == 201
    hid = r.json()["id"]
    d = client.delete(f"/api/v1/hero/{hid}")
    assert d.status_code == 200
    deleted = client.get("/api/v1/hero/deleted").json()
    assert any(h["id"] == hid for h in deleted)


def test_update_ability(client):
    abilities = client.get("/api/v1/ability/all").json()
    aid = abilities[0]["id"]
    r = client.patch(f"/api/v1/ability/{aid}", json={"strength": 99})
    assert r.status_code == 200
    assert r.json()["strength"] == 99


def test_ability_crud(client):
    r = client.post("/api/v1/ability", json={"name": "speed", "strength": 7})
    assert r.status_code == 201
    aid = r.json()["id"]
    assert client.get(f"/api/v1/ability/{aid}").status_code == 200
    assert client.delete(f"/api/v1/ability/{aid}").status_code == 200
