# Manual Migrations

This folder contains SQL code to be run manually after graphile-migrate migrations.

## Spectral Extension

The `spectral_extension/` folder contains the SQL for adding spectral data support to the ISO 28258 schema:

- `spectral_extension.sql` - Tables and functions for spectral observations
- `docs/readme.md` - Documentation for the spectral extension

To apply the spectral extension:

```bash
psql -d ghasis -f migrations/manual/spectral_extension/spectral_extension.sql
```

## ISO 28258 Bridge Functions

The `iso28258_bridge/` folder contains functions for creating data export views:

- `functions.sql` - Bridge functions for creating materialized views
- `README.md` - Documentation for the bridge functions

To apply:

```bash
psql -d ghasis -f migrations/manual/iso28258_bridge/functions.sql
```


## Application Order

When setting up a new database, apply manual migrations in this order:

1. Run graphile-migrate migrations first (`yarn gm migrate`)
2. Spectral extension (`spectral_extension/spectral_extension.sql`) - generic, optional
3. Bridge functions (`iso28258_bridge/functions.sql`) - generic, for data export views

**Note:** GhaSIS project-specific SQL (project record, metadata, permissions) and bulk ETL functions are included in the ISO 28258 v1.8 schema (via graphile-migrate).
