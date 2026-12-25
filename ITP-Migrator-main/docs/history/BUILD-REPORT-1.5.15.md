# ITP-Migrator 1.5.15 — IDONT-PANEL database migration hardening

## Scope

This build fixes the IDONT-PANEL TimescaleDB/PostgreSQL authentication and role-selection defects found by comparing the original PasarGuard panel, IDONT-PANEL 0.6.1, PGClockMG, and ITP-Migrator 1.5.14.

## Root causes addressed

1. IDONT-PANEL Compose creates the database login from `DB_USER` and initializes its password from `DB_PASSWORD`. The migration code could instead prefer a stale `POSTGRES_PASSWORD` carried over from a source backup.
2. Role synchronization could invent a `postgres` role when `POSTGRES_USER` was absent, even though the TimescaleDB volume had been initialized with `POSTGRES_USER=idontpanel`.
3. The restore helper could include database names as if they were login roles and, when role discovery failed, continue with guessed role names.
4. PgBouncer auth alignment rewrote the installer-configured `scram-sha-256` mode to `md5` without proving the auth-file/backend combination.
5. The previous installer healthcheck only checked whether the PgBouncer process was running, not whether the Panel's exact DB credentials could authenticate through it.

## Changes

- Made `DB_PASSWORD` canonical for IDONT-PANEL target installs and prioritized the verified live connection password.
- Removed guessed `postgres` and database-name roles from all password-recovery/mutation paths.
- Added role discovery and safe filtering before `ALTER ROLE`; if discovery fails, only the verified login role is eligible.
- Preserved configured PgBouncer authentication mode and recreated it with finalized credentials; no automatic SCRAM-to-MD5 rewrite remains.
- Added IDONT-PANEL installer preflight: authenticate through PgBouncer with `DB_USER`/`DB_PASSWORD` before reporting a healthy database deployment; on failure, stop the Panel container without deleting database files.
- Removed the retired PGP Bridge product namespace from active ITP-Migrator service paths, cookie/API labels, and diagnostics. The installer safely migrates old application/state/backup paths and disables the old unit after successful activation; ambiguous old+new data directories fail closed.
- Retained encryption-key preflight and Alembic one-shot key-file handoff from earlier builds.

## Validation

- `pytest`: 29 passed.
- Python `compileall`: passed.
- Bash syntax checks for ITP-Migrator, IDONT-PANEL `install.sh`, and `install-pro-safe.sh`: passed.
- ZIP integrity and SHA-256 are checked during packaging.

## Not claimed

No live VPS migration was run in this build environment. The build does not claim that a real-world migration or panel login has succeeded until the new ZIP is deployed and the PgBouncer authentication preflight and migration verification complete on the target server.
