# GhaSIS - Ghana Soil Information System Database

The **Ghana Soil Information System (GhaSIS) Database** is a national soil data infrastructure designed to systematically store, manage, and disseminate soil information for Ghana.  
It provides a standardized, interoperable, and scalable database aligned with international soil data standards to support research, agricultural development, land-use planning, and evidence-based decision-making.


## Overview

GhaSIS database provides a centralized, standards-based soil data for Ghana. The system integrates soil profile descriptions, laboratory analyses, sampling metadata, and spatial information from multiple sources into a single, consistent structure. 
It enables consistent storage, retrieval, and exchange of soil data from multiple sources, including legacy surveys, laboratory analyses, and field observations.

This project provides:
- **Database Schema**: PostgreSQL implementation of ISO 28258 soil data model
- **Migrations**: graphile-migrate for database schema management
- **ETL Tools**: Python scripts for importing soil data from CSV files


## Objectives

The key objectives of the GhaSIS Database are to:

- Provide a standardized national repository for soil data in Ghana
- Improve accessibility and reuse of soil information
- Support agricultural productivity, land management, and environmental monitoring
- Enable interoperability with regional and global soil databases
- Preserve legacy soil data in a modern, well-documented digital format


## System Architecture

The GhaSIS Database follows a modular and extensible architecture:

- **Database Layer**  
  PostgreSQL relational database for structured soil data storage

- **Schema Management Layer**  
  Graphile Migrate for version-controlled schema evolution

- **ETL Layer**  
  Python-based tools for extracting, validating, transforming, and loading soil data

- **Data Sources**  
  - Legacy soil surveys  
  - Laboratory analytical results  
  - Field sampling campaigns  
  - CSV and tabular datasets

This architecture allows the system to scale as new datasets and soil attributes are added.


## Database Schema

The database schema is based on **ISO 28258: Soil quality — Digital exchange of soil-related data**.

Core schema components include:

- **Soil Profiles**  
  Location, classification, land use, and site description

- **Soil Horizons and Layers**  
  Depth intervals, morphological descriptions, and horizon designation

- **Soil Properties**  
  Physical, chemical, and biological properties (e.g., texture, pH, organic carbon)

- **Analytical Methods**  
  Laboratory methods, standards, detection limits, and quality indicators

- **Metadata and Provenance**  
  Data source, survey/report date, survey team/report authors

Schema changes are tracked and applied through controlled database migrations to ensure data integrity and reproducibility.

Schema migrations are managed using **graphile-migrate** to ensure version control and reproducibility.


## ETL and Data Ingestion

The ETL (Extract, Transform, Load) pipeline enables systematic ingestion of soil datasets into the database.

ETL functionality includes:

- Validation of input CSV files
- Mapping of source fields to ISO 28258-compliant tables
- Unit standardization and controlled vocabulary checks
- Error logging and data quality reporting
- Batch loading into PostgreSQL

ETL scripts are written in Python and designed to be reusable and configurable for different datasets.


## Installation and Setup

## Prerequisites

- PostgreSQL 14+
- PostGIS extension
- Node.js 18+ and Yarn
- Python 3.10+ and [uv](https://docs.astral.sh/uv/)


## Quick Start

This repo uses **yarn zero install** (no `yarn install` needed) and **uv** for Python dependencies.

### 1. First-time Setup

```bash
corepack enable              # Enable yarn (one-time)
```

### 2. Configure Environment

Create a `.env` file with your database credentials:

```bash
DATABASE_URL=postgres://user:password@localhost:5432/ghasis
SHADOW_DATABASE_URL=postgres://user:password@localhost:5432/ghasis_shadow
ROOT_DATABASE_URL=postgres://user:password@localhost:5432/postgres
```

### 3. Initialize Database

```bash
yarn gm reset --erase
```

This will create the database with the ISO 28258 schema.

### 4. Apply Manual Migrations (Optional)

```bash
# Spectral extension (optional, for spectral data)
psql -d ghasis -f migrations/manual/spectral_extension/spectral_extension.sql
```

**Note:** Bridge functions are now included in ISO 28258 v1.9.

### 5. Run ETL

Two ETL scripts are available that produce **identical results**:

| Script         | Best For                              | Performance                    |
| -------------- | ------------------------------------- | ------------------------------ |
| `etl.py`       | Local development, debugging          | Fast on localhost              |
| `etl_bulk.py`  | Remote servers, production            | ~50-100x faster over network   |

Both scripts normalize whitespace in plot codes (e.g., "BA0092 " and "BA0092" are treated as the same plot), ensuring consistent data import regardless of minor data quality issues.

**Standard ETL** (row-by-row, good for localhost):

```bash
cd etl
uv run python etl.py \
  -u postgres -d ghasis -H localhost -p password -P 5432 -m allow \
  -F /path/to/field_data.csv \
  -C /path/to/soil_chem_data.csv
```

**Bulk ETL** (batch inserts, recommended for remote connections):

```bash
cd etl
uv run python etl_bulk.py \
  -u postgres -d ghasis -H remote-server.example.com -p password \
  -F /path/to/field_data.csv \
  -C /path/to/soil_chem_data.csv
```

**Note:** When re-importing data, always use `--delete-project` to avoid duplicate sites:

```bash
uv run python etl.py --delete-project \
  -u postgres -d ghasis -H localhost -p password -P 5432 -m allow \
  -F /path/to/field_data.csv \
  -C /path/to/soil_chem_data.csv
```

## Project Structure

```
ghasis/
├── .gmrc                    # Graphile Migrate configuration
├── package.json             # Node.js dependencies
├── migrations/
│   ├── setup/              # Initial schema files
│   │   ├── extensions.sql  # PostgreSQL extensions (postgis, pgcrypto)
│   │   └── iso28258_v1.9.sql # ISO 28258 data model (includes bridge functions)
│   ├── committed/          # Applied migrations (includes GhaSIS-specific)
│   ├── current.sql         # Work-in-progress migration
│   └── manual/             # SQL applied manually after migrations (optional)
│       └── spectral_extension/ # Spectral data support (generic)
└── etl/
    ├── pyproject.toml      # Python project config (uv)
    ├── uv.lock             # Locked dependencies
    ├── config.json         # Data mapping configuration
    ├── etl.py              # Standard ETL script (row-by-row)
    ├── etl_bulk.py         # Bulk ETL script (batch inserts)
    └── etl_utils/          # Utility functions
```

## Database Management

```bash
# Apply pending migrations
yarn gm migrate

# Watch mode for development
yarn gm watch

# Commit current migration
yarn gm commit --message "description"
```

## Documentation

- [Database Management](migrations.md) - Detailed graphile-migrate commands and options
- [ETL Documentation](etl/README.md) - Details on running the ETL pipeline
- [ISO 28258](https://github.com/ISRICWorldSoil/iso-28258) - Data model specification

## License

UNLICENSED - Internal use only


Acknowledgements
We gratefully acknowledge the Fertilizer and Soil Health Hub for West Africa and the Sahel for providing financial support for this project. We also thank ISRIC – World Soil Information for the technical expertise, and scientific guidance to the development of GhaSIS database, and the CSIR–Soil Research Institute for the valuable contributions of soil data. 