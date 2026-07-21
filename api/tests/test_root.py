import pytest


@pytest.mark.asyncio
async def test_root_returns_api_info(client):
    resp = await client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "GhaSIS API"
    assert data["version"] == "1.0.0"
    assert data["docs"] == "/docs"


@pytest.mark.asyncio
async def test_root_lists_all_endpoints(client):
    resp = await client.get("/")
    data = resp.json()
    expected = [
        "/projects", "/sites", "/plots", "/specimens",
        "/results/phys-chem", "/properties/phys-chem",
        "/properties/procedures", "/properties/units",
        "/organisations", "/organisations/individuals",
        "/exports/sites", "/exports/results",
    ]
    for ep in expected:
        assert ep in data["endpoints"]


@pytest.mark.asyncio
async def test_docs_available(client):
    resp = await client.get("/docs")
    assert resp.status_code == 200
