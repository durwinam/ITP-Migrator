# ITP-Migrator 1.5.17 Build Report

## Root cause
The destination IDONT-PANEL installer writes `DB_USER`, `DB_PASSWORD`, and `DB_NAME`; it does not rely on `POSTGRES_USER`/`POSTGRES_PASSWORD`/`POSTGRES_DB` in the app `.env`. A PasarGuard source backup can contribute those legacy variables during environment merge. The old direct-admin resolver explicitly selected `POSTGRES_USER` (or guessed `postgres`) and selected `POSTGRES_PASSWORD` before `DB_PASSWORD`, while final panel boot verification also preferred the legacy password. This could direct migration/auth recovery at a non-existent role or stale password, producing PostgreSQL SASL authentication failures.

## Changes
- Added IDONT destination environment recognition and made its installer-managed DB fields authoritative.
- Corrected direct-admin and general target connection resolution.
- Corrected final boot credential precedence and removed an unverified `postgres` role fallback.
- Added safe discovery for common IDONT-PANEL install/data directory variants while preserving explicit environment overrides.
- Preserved the 1.5.16 models-package correction.

## Verification
- Full pytest suite: 34 passed.
- Python compileall: passed.
- `bash -n install.sh`: passed.
- `import app.main` and direct model imports: passed.
- ZIP integrity: passed.

## Not verified
No live VPS, Docker stack, real PgBouncer authentication, production backup restore, or end-to-end migration was available in this build environment. The archive is regression-tested but must still be validated against the user's live stack.
