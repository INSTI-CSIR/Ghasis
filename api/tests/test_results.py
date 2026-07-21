import pytest


@pytest.mark.asyncio
async def test_phys_chem_results_returns_paginated(client):
    resp = await client.get("/results/phys-chem")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_phys_chem_results_has_expected_fields(client):
    resp = await client.get("/results/phys-chem", params={"page_size": 1})
    items = resp.json()["items"]
    assert len(items) >= 1
    r = items[0]
    assert "result_id" in r
    assert "specimen_id" in r
    assert "value" in r
    assert "property" in r
    assert "procedure" in r
    assert "unit" in r


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_property_id(client):
    resp = await client.get("/results/phys-chem", params={"property_id": 62})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1
    for item in resp.json()["items"]:
        assert item["property"]["id"] == 62


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_specimen_id(client):
    resp = await client.get("/results/phys-chem", params={"specimen_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1
    for item in resp.json()["items"]:
        assert item["specimen_id"] == 1


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_plot_id(client):
    resp = await client.get("/results/phys-chem", params={"plot_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_site_id(client):
    resp = await client.get("/results/phys-chem", params={"site_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_project_id(client):
    resp = await client.get("/results/phys-chem", params={"project_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_depth(client):
    resp = await client.get("/results/phys-chem", params={"depth_min": 0, "depth_max": 10})
    assert resp.status_code == 200
    for item in resp.json()["items"]:
        assert item["upper_depth"] >= 0
        assert item["lower_depth"] <= 10


@pytest.mark.asyncio
async def test_phys_chem_results_filter_by_value(client):
    resp = await client.get("/results/phys-chem", params={"value_min": 10, "value_max": 50})
    assert resp.status_code == 200
    for item in resp.json()["items"]:
        assert item["value"] >= 10
        assert item["value"] <= 50


@pytest.mark.asyncio
async def test_phys_chem_results_pagination(client):
    resp = await client.get("/results/phys-chem", params={"page": 2, "page_size": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert data["page"] == 2
    assert data["page_size"] == 5
