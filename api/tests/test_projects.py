import pytest


@pytest.mark.asyncio
async def test_list_projects_returns_paginated(client):
    resp = await client.get("/projects")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert "pages" in data
    assert data["page"] == 1
    assert data["page_size"] == 100
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_projects_contains_known_project(client):
    resp = await client.get("/projects")
    items = resp.json()["items"]
    names = [p["name"] for p in items]
    assert "GhaSIS" in names


@pytest.mark.asyncio
async def test_list_projects_search(client):
    resp = await client.get("/projects", params={"search": "ghasis"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert any("GhaSIS" in p["name"] for p in items)


@pytest.mark.asyncio
async def test_list_projects_search_no_match(client):
    resp = await client.get("/projects", params={"search": "nonexistent_xyz_123"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


@pytest.mark.asyncio
async def test_list_projects_pagination(client):
    resp = await client.get("/projects", params={"page": 1, "page_size": 1})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) <= 1
    assert data["page"] == 1
    assert data["page_size"] == 1


@pytest.mark.asyncio
async def test_get_project_by_id(client):
    resp = await client.get("/projects/1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["project_id"] == 1
    assert data["name"] == "GhaSIS"
    assert "sites" in data
    assert isinstance(data["sites"], list)


@pytest.mark.asyncio
async def test_get_project_has_sites(client):
    resp = await client.get("/projects/1")
    data = resp.json()
    if len(data["sites"]) > 0:
        site = data["sites"][0]
        assert "site_id" in site
        assert "site_code" in site
        assert "latitude" in site
        assert "longitude" in site


@pytest.mark.asyncio
async def test_get_project_not_found(client):
    resp = await client.get("/projects/999999")
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()
