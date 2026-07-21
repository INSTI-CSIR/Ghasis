import pytest


@pytest.mark.asyncio
async def test_list_plots_returns_paginated(client):
    resp = await client.get("/plots")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_list_plots_filter_by_site_id(client):
    resp = await client.get("/plots", params={"site_id": 1})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_plots_filter_by_project_id(client):
    resp = await client.get("/plots", params={"project_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_list_plots_search(client):
    resp = await client.get("/plots", params={"search": "AD0001"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert any(p["plot_code"] == "AD0001" for p in items)


@pytest.mark.asyncio
async def test_list_plots_pagination(client):
    resp = await client.get("/plots", params={"page": 1, "page_size": 2})
    assert resp.status_code == 200
    assert len(resp.json()["items"]) <= 2


@pytest.mark.asyncio
async def test_get_plot_by_id(client):
    resp = await client.get("/plots/1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["plot_id"] == 1
    assert "site_id" in data
    assert "specimens" in data
    assert "profiles" in data


@pytest.mark.asyncio
async def test_get_plot_has_specimens(client):
    resp = await client.get("/plots/1")
    specimens = resp.json()["specimens"]
    if specimens:
        s = specimens[0]
        assert "specimen_id" in s
        assert "code" in s
        assert "upper_depth" in s
        assert "lower_depth" in s


@pytest.mark.asyncio
async def test_get_plot_not_found(client):
    resp = await client.get("/plots/999999")
    assert resp.status_code == 404
