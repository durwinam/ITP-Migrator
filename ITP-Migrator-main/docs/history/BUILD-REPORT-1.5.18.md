# ITP-Migrator 1.5.18 — Build and safety report

## Changes

- IDONT-PANEL environment detection now makes `DB_PASSWORD` authoritative for the installed destination layout, even when stale PasarGuard `POSTGRES_PASSWORD` values remain in the same `.env`.
- Legacy PasarGuard source environments retain `POSTGRES_PASSWORD` preference when no IDONT destination markers are present.
- Candidate metadata preserves the environment classification through the server-side secret vault so the wizard and autopass use the same choice.
- PostgreSQL native replacement no longer uses `TRUNCATE ... CASCADE`; it deletes only explicitly selected tables, child-first, and rolls back preparation on an error.
- MySQL native replacement uses child-first `DELETE` rather than `TRUNCATE`, fails closed on invalid identifiers or SQL errors, and rolls back the preparation transaction on failure.
- SQLite native replacement no longer silently ignores table deletion errors.

## Verification

- `python -m pytest -q`: 36 passed.
- `python -m compileall -q app`: passed.
- `bash -n install.sh`: passed.
- `import app.main`: passed.
- Credential priority smoke tests: IDONT target chooses `DB_PASSWORD`; legacy PasarGuard source chooses `POSTGRES_PASSWORD`.

## Important limitations

- No live VPS, Docker Compose, TimescaleDB, PgBouncer, or full production backup/restore test was performed.
- The migration still depends on the existing verified pre-migration safety backup and automatic rollback flow. This build does not claim zero-risk or guaranteed migration.
- MySQL DDL/engine behavior and PostgreSQL permission-dependent FK handling must be validated against representative real installations before broad production rollout.
