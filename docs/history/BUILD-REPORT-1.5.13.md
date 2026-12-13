# ITP-Migrator 1.5.13 — IDONT-PANEL Alembic key handoff

## Root cause
The migration service validated and persisted `PASARGUARD_ENCRYPTION_KEY` on the host, but its one-shot `docker run ... python -m alembic` command forwarded only `SQLALCHEMY_DATABASE_URL`. IDONT-PANEL reads the encryption key through `config.runtime_settings` / `app.db.secure_types`, so Alembic inside the panel image saw no key and aborted at revision `e63a0f4c9d21`.

## Fix
- Read the persistent destination key from the configured IDONT-PANEL `.env` file.
- Validate Fernet key shape before launching Alembic; do not generate or rotate keys in this path.
- Forward only that key through a mode-0600 temporary Docker env file.
- Remove the temporary env file after success or failure.
- Apply to every Alembic operation using the shared runner (`heads`, `upgrade`, retries, and recovery).
- Keep the PGP Bridge / ITP-Migrator runner implementation synchronized.

## Verification
- `pytest`: 19 passed.
- `compileall`: passed.
- `bash -n install.sh`: passed.
- IDONT-PANEL installer syntax checks: passed.
- Added regression coverage for spaced `.env` assignment, missing/invalid key rejection, key-only env forwarding, and temporary secret cleanup.

A live VPS migration and interactive panel login were not performed in this build environment.
