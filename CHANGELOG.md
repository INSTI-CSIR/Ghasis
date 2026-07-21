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


## [1.1.0] - 2026-07-21

### Added

- **Analysis API endpoints** (`api/app/routes/analysis.py`):
  - `GET /analysis/stats` — per-site statistical summary (mean, median, stddev, quartiles, min/max)
  - `GET /analysis/correlation` — correlation between two properties with scatter data and Pearson r
  - `GET /analysis/descriptive` — descriptive results at plot or specimen level
  - `GET /analysis/soil-types` — FAO or Ghana soil type distribution

- **New export endpoints** (`api/app/routes/exports.py`):
  - `GET /exports/specimens` — CSV export of specimens with plot/site context
  - `GET /exports/plots` — CSV export of plots with coordinates, altitude, and specimen counts
  - `GET /exports/geojson` — GeoJSON FeatureCollection of all sites for GIS tools

- **Dashboard Explorer enhancements** (`api/dashboard/app.py`):
  - New **Plots** tab with drill-down to specimens and profiles
  - Improved navigation between related entities

- **Dashboard Advanced Analysis page** (`api/dashboard/app.py`):
  - **Correlation** tab — scatter plot with regression line and Pearson r coefficient
  - **Multi-Property Comparison** tab — grouped bar chart and normalized z-score trends across sites
  - **Statistical Summary** tab — per-site stats with error bars, quartile box plots, and overall statistics
  - **Heatmap Map** tab — sites colored by mean property value (blue→red gradient)
  - **Soil Types** tab — pie and bar chart of FAO/Ghana classification distribution

- **Dashboard Export page enhancements** (`api/dashboard/app.py`):
  - GeoJSON download button for site data
  - Plots CSV download with optional project filter
  - Specimens CSV download with optional site filter

### Changed

- **Dashboard page count**: navigation expanded from 4 to 5 pages (added "Advanced Analysis")
- **Root endpoint** (`api/app/main.py`): updated endpoints list to include all new analysis and export routes

### Fixed

- **`page_size` validation** (`api/dashboard/app.py:51`): changed `page_size` from 5000 to 1000
  to comply with the API's maximum constraint of 1000
