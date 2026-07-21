# GhaSIS Installation Guide

## Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| PostgreSQL | 14+ | Database engine (requires PostGIS extension) |
| Node.js | 18+ | Schema migration tooling |
| Python | 3.10+ | ETL data pipeline |
| [uv](https://docs.astral.sh/uv/) | latest | Python package manager |

### Install PostgreSQL

```bash
# Ubuntu / Debian
sudo apt install postgresql postgresql-client postgresql-contrib

# Fedora
sudo dnf install postgresql-server postgresql-contrib

# Arch
sudo pacman -S postgresql

# macOS
brew install postgresql
```

Ensure the **PostGIS** extension is available (`pg_config --version` to check your version, then install e.g. `postgresql-16-postgis` on Ubuntu or `postgis` via brew).

### Install Node.js & Yarn

```bash
# Install Node.js 18+ (recommended: via nvm)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
nvm install 22

# Install Yarn
npm install -g yarn
```

### Install Python & uv

```bash
# Install Python 3.10+
sudo apt install python3 python3-pip   # Ubuntu/Debian
brew install python                    # macOS

# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Quick Install (Automated)

```bash
chmod +x setup.sh
./setup.sh
```

The script will:

1. Verify all prerequisites
2. Prompt for database connection details
3. Create a `.env` file with connection strings
4. Initialize the database schema via graphile-migrate
5. Restore the data dump (`db_dump/dump_march_2026.backup`)
6. Optionally apply the spectral extension
7. Install Python ETL dependencies

For unattended install:

```bash
./setup.sh --non-interactive
```

Set environment variables `PGUSER`, `PGPASSWORD`, `PGHOST`, `PGPORT`, `PGDATABASE` to override defaults, or skip steps with `SKIP_DB_CREATE=1`, `SKIP_DUMP=1`, `SKIP_ETL_DEPS=1`.

---

## Manual Install

### 1. Configure Environment

Create a `.env` file in the project root:

```bash
ROOT_DATABASE_URL=postgres://postgres:password@localhost:5432/postgres
DATABASE_URL=postgres://ghasis:ghasis@localhost:5432/ghasis
SHADOW_DATABASE_URL=postgres://ghasis:ghasis@localhost:5432/ghasis_shadow
```

> **Note:** `ROOT_DATABASE_URL` is used by graphile-migrate to drop/recreate the database. It connects
> via TCP (`localhost`), so the `postgres` user must have a password set and `pg_hba.conf` must allow
> password authentication for `127.0.0.1/32`. If you see `password authentication failed for user "postgres"`,
> run: `sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'yourpassword';"`

### 2. Create Database User and Databases

The `ghasis` database user requires **superuser** privileges to create extensions (PostGIS, pgcrypto)
during schema initialization.

```bash
sudo -u postgres psql -c "CREATE USER ghasis WITH PASSWORD 'ghasis' SUPERUSER CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE ghasis OWNER ghasis;"
sudo -u postgres psql -c "CREATE DATABASE ghasis_shadow OWNER ghasis;"
```

> **Important:** `SUPERUSER` is required because `yarn gm reset --erase` runs the setup SQL
> (`migrations/setup/extensions.sql`) as the `DATABASE_URL` user, which creates PostGIS and pgcrypto
> extensions. Without superuser, you will see: `permission denied to create extension "postgis"`.

### 3. Install Dependencies

```bash
corepack enable                  # Enable yarn via corepack (one-time, required)

# Node.js dependencies (zero-install, just ensures yarn is ready)
yarn install

# Python ETL dependencies
cd etl && uv sync && cd ..

# Python API dependencies
cd api && uv sync && cd ..
```

### 4. Initialize Database

This creates the `ghasis` database, enables PostGIS and pgcrypto, and applies the full ISO 28258 schema.

```bash
yarn gm reset --erase
```

### 5. Restore Data Dump

Load the pre-existing data snapshot. Use `-U ghasis -h 127.0.0.1` to connect via TCP with password
authentication (running as `root` will fail with peer auth since there is no `root` PostgreSQL user):

```bash
PGPASSWORD=ghasis pg_restore --no-owner --no-privileges \
  -U ghasis -h 127.0.0.1 -d ghasis \
  db_dump/dump_march_2026.backup
```

> **Note:** If the dump file was exported with `--clean`, you may see non-fatal errors about schemas
> already existing. These can be ignored as long as the data rows are restored.

### 6. Apply Manual Migrations (Optional)

```bash
# Spectral data support
psql -d ghasis -f migrations/manual/spectral_extension/spectral_extension.sql
```

---

## Verify Installation

```bash
# Check database connection (use TCP to match .env credentials)
PGPASSWORD=ghasis psql -U ghasis -h 127.0.0.1 -d ghasis -c "SELECT COUNT(*) FROM core.project;"

# Check schema version
PGPASSWORD=ghasis psql -U ghasis -h 127.0.0.1 -d ghasis \
  -c "SELECT * FROM graphile_migrate.migrations ORDER BY id DESC LIMIT 5;"

# Verify ETL Python deps
cd etl && uv run python -c "import psycopg2; print('ETL OK')" && cd ..

# Verify API Python deps
cd api && uv run python -c "import fastapi; print('API OK')" && cd ..

# Run ETL web UI
cd etl && uv run etl-ui
```

## Running the ETL

```bash
# Command line (bulk insert, recommended)
cd etl
uv run python etl_bulk.py \
  -u user -d ghasis -H localhost -p password \
  -F /path/to/field_data.csv \
  -C /path/to/soil_chem_data.csv

# Web interface
cd etl && uv run etl-ui
```

## REST API

The `api/` directory provides a FastAPI-based REST API for querying the database.

### Setup

```bash
cd api && uv sync
```

### Run

```bash
cd api && uv run ghasis-api
# or: uv run python -m app.run
```

Server starts at `http://localhost:8000`. Open `http://localhost:8000/docs` for interactive API docs.

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/projects` | List projects |
| GET | `/projects/{id}` | Project details with its sites |
| GET | `/sites` | List sites (filter by `project_id`, `bbox`, `search`) |
| GET | `/sites/{id}` | Site details with plots |
| GET | `/plots` | List plots (filter by `site_id`, `project_id`, `search`) |
| GET | `/plots/{id}` | Plot details with specimens and profiles |
| GET | `/specimens` | List specimens (filter by `plot_id`, `site_id`) |
| GET | `/specimens/{id}` | Specimen details with all results (phys-chem, desc, text) |
| GET | `/results/phys-chem` | Query phys-chem results (filter by property, plot, site, depth, value) |
| GET | `/properties/phys-chem` | List measurable soil properties |
| GET | `/properties/procedures` | List analytical procedures |
| GET | `/properties/units` | List units of measure |
| GET | `/organisations` | List organisations/laboratories |
| GET | `/organisations/individuals` | List individuals (filter by `organisation_id`) |
| GET | `/exports/sites` | Download sites as CSV |
| GET | `/exports/results` | Download results as CSV |

### Pagination

All list endpoints support `page` and `page_size` query parameters (default: page=1, page_size=100, max 1000).

### Spatial Filtering

`GET /sites?bbox=min_lon,min_lat,max_lon,max_lat` — filter sites within a bounding box using PostGIS.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GHASIS_DB_HOST` | localhost | PostgreSQL host |
| `GHASIS_DB_PORT` | 5432 | PostgreSQL port |
| `GHASIS_DB_USER` | ghasis | Database user |
| `GHASIS_DB_PASSWORD` | ghasis | Database password |
| `GHASIS_DB_NAME` | ghasis | Database name |
| `GHASIS_API_HOST` | 0.0.0.0 | API bind address |
| `GHASIS_API_PORT` | 8000 | API port |
| `GHASIS_PAGE_SIZE` | 100 | Default page size |

## Project Structure

```
ghasis/
├── .env                    # Database connection strings
├── setup.sh                # Automated setup script
├── package.json            # Node.js / Yarn project
├── .gmrc                   # Graphile Migrate configuration
├── migrations/
│   ├── setup/              # Extensions + ISO 28258 schema
│   ├── committed/          # Applied migration files
│   └── manual/             # Optional manual SQL (spectral extension)
├── db_dump/
│   └── dump_march_2026.backup  # Data snapshot
├── api/                    # REST API (FastAPI)
│   ├── pyproject.toml
│   ├── app/
│   │   ├── main.py         # FastAPI application
│   │   ├── config.py       # Settings
│   │   ├── database.py     # asyncpg connection pool
│   │   ├── models.py       # Pydantic models
│   │   └── routes/         # Route handlers
│   │       ├── sites.py
│   │       ├── plots.py
│   │       ├── specimens.py
│   │       ├── results.py
│   │       ├── projects.py
│   │       ├── properties.py
│   │       ├── organisations.py
│   │       └── exports.py
└── etl/
    ├── pyproject.toml      # Python project config
    ├── config.json         # ETL field mapping
    ├── etl.py              # Standard ETL (row-by-row)
    ├── etl_bulk.py         # Bulk ETL (batch inserts)
    └── frontend/           # Streamlit web UI
```
