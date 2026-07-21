import pytest


@pytest.mark.asyncio
async def test_list_sites_returns_paginated(client):
    resp = await client.get("/sites")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_list_sites_has_expected_fields(client):
    resp = await client.get("/sites", params={"page_size": 1})
    items = resp.json()["items"]
    assert len(items) >= 1
    site = items[0]
    assert "site_id" in site
    assert "site_code" in site
    assert "latitude" in site
    assert "longitude" in site


@pytest.mark.asyncio
async def test_list_sites_filter_by_project_id(client):
    resp = await client.get("/sites", params={"project_id": 1})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    for item in data["items"]:
        assert "site_id" in item


@pytest.mark.asyncio
async def test_list_sites_search_by_code(client):
    first = await client.get("/sites", params={"page_size": 1})
    if first.json()["items"]:
        code = first.json()["items"][0]["site_code"]
        if code:
            resp = await client.get("/sites", params={"search": code[:3]})
            assert resp.status_code == 200
            assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_list_sites_bbox_filter(client):
    resp = await client.get("/sites", params={"bbox": "-0.5,5.7,-0.4,5.8"})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 0


@pytest.mark.asyncio
async def test_get_site_by_id(client):
    resp = await client.get("/sites/1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["site_id"] == 1
    assert "plots" in data
    assert isinstance(data["plots"], list)


@pytest.mark.asyncio
async def test_get_site_has_plot_summaries(client):
    resp = await client.get("/sites/1")
    plots = resp.json()["plots"]
    if plots:
        p = plots[0]
        assert "plot_id" in p
        assert "plot_code" in p
        assert "latitude" in p
        assert "longitude" in p


@pytest.mark.asyncio
async def test_get_site_not_found(client):
    resp = await client.get("/sites/999999")
    assert resp.status_code == 404
