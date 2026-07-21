import pytest


@pytest.mark.asyncio
async def test_export_sites_csv(client):
    resp = await client.get("/exports/sites")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv; charset=utf-8"
    assert "ghasis_sites.csv" in resp.headers.get("content-disposition", "")
    lines = resp.text.strip().split("\n")
    assert len(lines) >= 2
    header = lines[0]
    assert "site_id" in header
    assert "site_code" in header
    assert "longitude" in header
    assert "latitude" in header
    assert "projects" in header
    assert "plot_count" in header


@pytest.mark.asyncio
async def test_export_sites_csv_with_project_filter(client):
    resp = await client.get("/exports/sites", params={"project_id": 1})
    assert resp.status_code == 200
    lines = resp.text.strip().split("\n")
    assert len(lines) >= 2


@pytest.mark.asyncio
async def test_export_sites_csv_with_bbox(client):
    resp = await client.get("/exports/sites", params={"bbox": "-0.5,5.7,-0.4,5.8"})
    assert resp.status_code == 200
    lines = resp.text.strip().split("\n")
    assert len(lines) >= 1


@pytest.mark.asyncio
async def test_export_results_csv(client):
    resp = await client.get("/exports/results")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv; charset=utf-8"
    assert "ghasis_results.csv" in resp.headers.get("content-disposition", "")
    lines = resp.text.strip().split("\n")
    assert len(lines) >= 2
    header = lines[0]
    assert "result_id" in header
    assert "value" in header
    assert "property" in header


@pytest.mark.asyncio
async def test_export_results_csv_with_filters(client):
    resp = await client.get("/exports/results", params={
        "project_id": 1,
        "property_id": 9,
    })
    assert resp.status_code == 200
    lines = resp.text.strip().split("\n")
    assert len(lines) >= 1
