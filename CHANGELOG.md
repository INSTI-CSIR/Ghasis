# Changelog

All notable changes to GhaSIS will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/).


## [Unreleased]

### Added

- **API integration test suite** (`api/tests/`): 62 tests covering all 17 endpoints
  - Tests for projects, sites, plots, specimens, results, properties, organisations, and exports
  - Validates pagination, filtering, search, response structure, and 404 handling
  - Uses httpx AsyncClient with session-scoped asyncpg pool against the live database
  - Run with: `cd api && uv run pytest tests/ -v`

- **Streamlit dashboard** (`api/dashboard/app.py`): interactive data exploration UI
  - Overview page with KPI cards and pydeck scatter map of all sites
  - Explorer page with tabbed browsing of projects, sites, and specimens with drill-down
  - Soil Analysis page with property selector, depth range filtering, and plotly charts
    (bar charts, histograms, box plots by depth bin)
  - Export page for downloading sites and results CSVs with optional filters
  - Run with: `cd api && uv run streamlit run dashboard/app.py`

### Fixed

- **CSV export crash** (`api/routes/exports.py:57`): `", ".join(r["projects"])` failed with
  `TypeError` when `ARRAY_AGG(DISTINCT p.name)` returned arrays containing `None` for sites
  with no associated projects. Fixed by filtering out `None` values before joining.

### Changed

- **README.md**: added REST API section with endpoint table, test instructions, dashboard
  documentation, and updated project structure to include `tests/` and `dashboard/` directories.

- **Dependencies** (`api/pyproject.toml`): added pytest, pytest-asyncio, httpx as dev
  dependencies; added streamlit and plotly as runtime dependencies for the dashboard.
  Added pytest configuration (`asyncio_mode = "auto"`, session-scoped loop).
