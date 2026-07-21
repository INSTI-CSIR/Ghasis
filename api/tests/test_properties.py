import pytest


@pytest.mark.asyncio
async def test_list_phys_chem_properties(client):
    resp = await client.get("/properties/phys-chem")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    item = data["items"][0]
    assert "property_phys_chem_id" in item
    assert "label" in item
    assert "uri" in item


@pytest.mark.asyncio
async def test_list_phys_chem_properties_search(client):
    resp = await client.get("/properties/phys-chem", params={"search": "Carbon"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert any("Carbon" in p["label"] for p in items)


@pytest.mark.asyncio
async def test_list_procedures(client):
    resp = await client.get("/properties/procedures")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    item = data["items"][0]
    assert "procedure_phys_chem_id" in item
    assert "label" in item
    assert "uri" in item


@pytest.mark.asyncio
async def test_list_procedures_search(client):
    resp = await client.get("/properties/procedures", params={"search": "Total"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1


@pytest.mark.asyncio
async def test_list_units(client):
    resp = await client.get("/properties/units")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    item = data["items"][0]
    assert "unit_of_measure_id" in item
    assert "label" in item
    assert "uri" in item


@pytest.mark.asyncio
async def test_list_units_search(client):
    resp = await client.get("/properties/units", params={"search": "Percent"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert any("Percent" in u["label"] for u in items)


@pytest.mark.asyncio
async def test_list_units_search_no_match(client):
    resp = await client.get("/properties/units", params={"search": "nonexistent_unit_xyz"})
    assert resp.status_code == 200
    assert resp.json()["total"] == 0
