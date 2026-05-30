# ISO 28258 ETL

ETL tools for importing soil data into ISO 28258 PostgreSQL databases.

## Quick Start

### Prerequisites

- PostgreSQL database with ISO 28258 schema
- Python 3.10+
- [uv](https://docs.astral.sh/uv/) package manager

### Web Interface (Recommended for Non-Technical Users)

The easiest way to run the ETL:

```bash
cd etl
uv run etl-ui
```

Or use the launcher scripts in `frontend/`:
- **Windows**: Double-click `run.bat`
- **Mac/Linux**: Run `./run.sh`

This opens a browser-based interface where you can:
- Configure database connection
- Upload CSV files (field data, soil chemistry, spectral data)
- Run the import with visual feedback

### Command Line

Two scripts available with **identical results**:

| Script        | Best For                    | Performance                  |
|---------------|-----------------------------|-----------------------------|
| `etl.py`      | Local development, debugging | Fast on localhost           |
| `etl_bulk.py` | Remote servers, production   | ~50-100x faster over network |

**Basic usage:**

```bash
cd etl
uv run python etl_bulk.py \
  -u <user> -d <dbname> -H <host> -p <password> \
  -F <field-data.csv> \
  -C <soil-chem-data.csv>
```

**Common options:**

| Option             | Description                                    |
|--------------------|------------------------------------------------|
| `-F`, `--field-data` | Field/profile data CSV (required)            |
| `-C`, `--soil-chem-data` | Soil chemistry CSV (specimens/elements) |
| `-S`, `--spectral-data` | Spectral data CSV (specimens/elements)   |
| `-c`, `--config`   | Config file (default: config.json)             |
| `--delete-project` | Delete project data before import              |
| `--erase`          | Delete ALL data (requires `--yes-i-am-sure`)   |

**Note:** At least one of `-C` or `-S` is required.

## Configuration

Edit [config.json](config.json) to map CSV columns to database fields:

```json
{
  "project": {
    "name": "MyProject",
    "mapping_rules": {
      "site": { "position": { "latitude": { "column_name": "lat" } } },
      "specimen": { "phys_chem_results": [...] }
    }
  }
}
```

A JSON Schema (`config_schema.json`) defines the full structure - the web interface uses it to render the configuration form dynamically.

Key sections:
- **site/plot**: Location and profile metadata
- **specimen**: Sample identification and depth
- **phys_chem_results**: Lab measurements with property/procedure/unit URIs
- **spectra_derived_results**: Results derived from spectral analysis with predictive model metadata

### Configuration Value Syntax

Config values support both column-based lookups and static defaults:

```json
{
  "laboratory": {
    "column_name": "lab_column",
    "default_value": "Default Lab Name"
  }
}
```

- **column_name**: CSV column to read the value from (case-insensitive)
- **default_value** or **name**: Fallback value when column is empty or not specified

Both `default_value` and `name` keys are supported for static values.

### Multi-Laboratory Mode

For datasets with measurements from multiple laboratories (e.g., different extraction methods), use the `laboratory_type` field in `phys_chem_results`:

```json
{
  "specimen": {
    "organization": {
      "laboratory_melich3": {
        "name": "Lab A"
      },
      "laboratory_basic_wet_chem": {
        "name": "Lab B"
      }
    },
    "phys_chem_results": [
      {
        "column_name": "P_melich",
        "laboratory_type": "melich3",
        "db_property_uri": "...",
        "db_procedure_uri": "...",
        "db_unit_uri": "..."
      },
      {
        "column_name": "P_wet",
        "laboratory_type": "basicwet",
        "db_property_uri": "...",
        "db_procedure_uri": "...",
        "db_unit_uri": "..."
      }
    ]
  }
}
```

When `laboratory_type` is present in any `phys_chem_results` item, the ETL automatically:
1. Detects multi-laboratory mode
2. Creates separate specimens for each laboratory type
3. Associates each specimen with the correct laboratory organization

The `laboratory_type` value maps to config keys: `melich3` → `laboratory_melich3`, `basicwet` → `laboratory_basic_wet_chem`.

## Multi-Project Support

Load multiple projects into the same database:

```bash
# Load project A
uv run python etl_bulk.py -c project_a_config.json -F project_a_field.csv -C project_a_chem.csv ...

# Load project B (same database)
uv run python etl_bulk.py -c project_b_config.json -F project_b_field.csv -C project_b_chem.csv ...

# Reload only project A
uv run python etl_bulk.py -c project_a_config.json --delete-project -F project_a_field.csv ...
```

## Data Quality

Both ETL scripts handle common data quality issues:
- **Whitespace normalization**: "BA0092", "BA0092 ", " BA0092" are treated as the same plot
- **Case-insensitive matching**: Column names matched regardless of case
- **Out-of-bounds values**: Logged and skipped without aborting

### Incremental Data Import Warning

**WARNING:** The ETL does NOT prevent duplicate specimens. Sites and plots use `ON CONFLICT DO NOTHING`, but specimens are always inserted as new records.

When running multiple ETL imports:

- **Always use `--delete-project`** when re-running with overlapping data
- **OR** ensure your CSV files contain truly non-overlapping rows between runs

Failing to do so will result in duplicate specimens in your database.

## Web Interface Details

The `frontend/` directory contains a Streamlit-based web interface for users who prefer not to use the command line.

### Features

- **Database Connection**: Configure host, port, user, password, database, SSL mode
- **File Uploads**: Drag-and-drop CSV files (profiles, specimens/elements)
- **Configuration**: Use default config.json or upload custom config
- **Options**: Delete existing project data before import
- **Output**: View ETL logs and success/error status

### How It Works

The web interface wraps `etl_bulk.py` with a browser-based form. When you click "Run ETL":

1. Uploaded files are saved to temporary locations
2. The bulk ETL runs with your selected options
3. Logs are captured and displayed in the browser
4. Temporary files are cleaned up

### Running the Interface

Three equivalent ways to start:

```bash
# Option 1: uv script (from etl/ directory)
uv run etl-ui

# Option 2: Shell script (Mac/Linux)
./frontend/run.sh

# Option 3: Batch file (Windows - double-click)
frontend\run.bat
```

The launcher scripts handle dependency installation (`uv sync`) and Streamlit configuration automatically.

### Stopping the Interface

- Click "Stop ETL Interface" button in the sidebar
- Or close the terminal window
- Or press Ctrl+C in the terminal

## Project Structure

```text
etl/
├── etl.py              # Standard ETL (row-by-row)
├── etl_bulk.py         # Bulk ETL (batch inserts)
├── config.json         # Field mapping configuration
├── config_schema.json  # JSON Schema for config validation and UI rendering
├── frontend/           # Web interface (schema-driven)
│   ├── app.py          # Streamlit application
│   ├── run.py          # Entry point for uv run etl-ui
│   ├── run.bat         # Windows launcher
│   └── run.sh          # Mac/Linux launcher
└── etl_utils/          # Shared utilities
```
