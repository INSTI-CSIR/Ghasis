import pytest


@pytest.mark.asyncio
async def test_list_specimens_returns_paginated(client):
    resp = await client.get("/specimens")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_specimens_filter_by_plot_id(client):
    resp = await client.get("/specimens", params={"plot_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_list_specimens_filter_by_site_id(client):
    resp = await client.get("/specimens", params={"site_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_list_specimens_search(client):
    resp = await client.get("/specimens", params={"search": "GH_AD0001"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1


@pytest.mark.asyncio
async def test_get_specimen_by_id(client):
    resp = await client.get("/specimens/1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["specimen_id"] == 1
    assert data["code"] == "GH_AD0001_01"
    assert data["plot_id"] == 1
    assert data["upper_depth"] == 0
    assert data["lower_depth"] == 10


@pytest.mark.asyncio
async def test_get_specimen_has_phys_chem_results(client):
    resp = await client.get("/specimens/1")
    results = resp.json()["phys_chem_results"]
    assert len(results) >= 1
    r = results[0]
    assert "result_phys_chem_specimen_id" in r
    assert "value" in r
    assert "observation" in r
    obs = r["observation"]
    assert "property" in obs
    assert "procedure" in obs
    assert "unit" in obs
    assert "label" in obs["property"]
    assert "label" in obs["procedure"]
    assert "label" in obs["unit"]


@pytest.mark.asyncio
async def test_get_specimen_empty_results(client):
    resp = await client.get("/specimens/1")
    data = resp.json()
    assert isinstance(data["desc_results"], list)
    assert isinstance(data["text_results"], list)


@pytest.mark.asyncio
async def test_get_specimen_not_found(client):
    resp = await client.get("/specimens/999999")
    assert resp.status_code == 404
