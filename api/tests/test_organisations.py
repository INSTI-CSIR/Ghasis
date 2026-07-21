import pytest


@pytest.mark.asyncio
async def test_list_organisations(client):
    resp = await client.get("/organisations")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_list_organisations_search(client):
    resp = await client.get("/organisations", params={"search": "test"})
    assert resp.status_code == 200
    assert isinstance(resp.json()["items"], list)


@pytest.mark.asyncio
async def test_list_individuals(client):
    resp = await client.get("/organisations/individuals")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_list_individuals_search(client):
    resp = await client.get("/organisations/individuals", params={"search": "test"})
    assert resp.status_code == 200
    assert isinstance(resp.json()["items"], list)


@pytest.mark.asyncio
async def test_list_individuals_filter_by_organisation(client):
    resp = await client.get("/organisations/individuals", params={"organisation_id": 1})
    assert resp.status_code == 200
    assert isinstance(resp.json()["items"], list)
