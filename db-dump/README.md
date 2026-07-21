# Database dumps

## Files

### dump_july_2026.sql (recommended)

Plain SQL dump, restorable with `psql` on PostgreSQL 14 or newer.

- Source: local development database (`ghasis_new`), dumped 2026-07-15.
- Created with: `pg_dump 18.4 -Fp --no-owner --no-acl --no-statistics --encoding=UTF8`.
- Two edits were made after dumping, both for compatibility with older clients and servers:
  - the line `SET transaction_timeout = 0;` was removed (that setting only exists on PostgreSQL 17+ and would abort a restore on older servers when `ON_ERROR_STOP` is set);
  - the `\restrict` / `\unrestrict` guard lines were removed (only recognised by recent psql minor releases).
- Owners and grants are stripped (`--no-owner --no-acl`); everything is owned by the user running the restore.

Restore:

```sh
createdb ghasis
psql -v ON_ERROR_STOP=1 -d ghasis -f dump_july_2026.sql
```

Requirements:

- PostGIS must be installed on the server (the dump runs `CREATE EXTENSION postgis`).

### dump_march_2026.backup (legacy)

Custom-format archive (v1.16) taken from the production PostgreSQL 14.23 server on 2026-06-04 with pg_dump 18.3. Because the archive version follows the pg_dump binary, not the source server, this file can only be read reliably by `pg_restore` 17 or newer.

Restore (pg_restore 17+ only):

```sh
createdb ghasis
pg_restore --no-owner --no-acl -d ghasis dump_march_2026.backup
```

## Checksums (sha256)

Verify after transfer with `shasum -a 256 <file>`:

```text
a08e33e598578e9725bcd2861184437393f9891dd72261c43b56ddc1810ca28f  dump_july_2026.sql
426f8beeda40fa42e89026dfa4de9b1910d66158948c8ad3c01e0fbcf5e45192  dump_march_2026.backup
```

## Notes on the data

- The dataset uses the site → plot → specimen branch of the ISO 28258 model. The `core.profile`, `core.element` and `core.surface` tables are empty by design; this is not a sign of a failed restore.
- Expected key counts after a successful restore: `core.site` 2,238; `core.plot` 2,221; `core.specimen` 9,125; `core.result_phys_chem_specimen` 100,896.
- The dump includes the `core`, `metadata`, `public` and `graphile_migrate` schemas, plus the three materialised views (`vw_observation_snapshot`, `vw_profile_snapshot`, `vw_layer_snapshot`), refreshed at the end of the restore.
