## 1.5.26 — SQLite target batches inserts (full 530k-row migration: 245s -> 12s); myhosts host preferences and usage logs migrated

## 1.5.25 — copy the new mtproto_tunnels table (tunnels are no longer lost when changing database)

## 1.5.24 — IDONT-PANEL 0.9.x column coverage

- Boolean coercion is now table-aware and covers the 0.9.x columns that were only handled by the target's column type before (`admins.my_hosts_enabled/suboperators_enabled/parent_blocked/mtproto_operator_enabled`, `admin_audit_logs.success`, `admin_host_preferences.is_assigned/is_enabled`, `inbound_coefficients.limit_reached/sync_pending`, `node_inbound_policies.usage_coefficient_override`, `user_external_resources.enabled`, `admin_mtproto_proxies.enabled`).
- Applies to every engine pair (SQLite/MySQL/MariaDB/PostgreSQL/TimescaleDB), including SQLite and MySQL targets where textual values such as "true" previously passed through unchanged.
- Generic column names (e.g. `user_hwids.hwid`) are deliberately not treated as booleans/JSON.
- Table list/order verified against IDONT-PANEL 0.9.2 (alembic head f4a8c2d91e70): no table missing.

## 1.5.23 — Fix "Can't locate revision" when syncing Alembic on restore

- Live target DB with an unknown alembic revision (e.g. e7c1f4a92b60 from a newer upstream backup) is now healed instead of silently refused.
- On the live IDONT-PANEL target the stamp goes to the IDONT bridge revision (0f8a6c2d9e41), not head, so IDONT-only migrations (mtproto_proxy_ids, inbound tables) still run.
- Bridge is used only for upstream-shaped DBs; DBs that already have IDONT columns are stamped head.
- Web UI/API version was hardcoded to 1.5.15; now read from the VERSION file (UI, /api version, cache-bust).
- Unhandled server errors now return JSON with the real error (and log the traceback) instead of a bare "Internal Server Error".
- Missing-revision fallback added inside the upgrade/heal loop.

## 1.5.22 — Faster migration/restore data copy

- Row-batch size for bulk tables (usage history) raised to 2000 for both MySQL/MariaDB and PostgreSQL/TimescaleDB writers (fewer round trips; automatic row-by-row fallback unchanged).
- Shorter fixed settle delays after stopping the panel stack, before the first startup check and after the PgBouncer restart. Health-poll intervals and failure-detection thresholds are unchanged, so detection safety is the same.

## 1.5.21 — IDONT-PANEL 0.8.x compatibility

- Copy order now includes the 0.8.x tables `admin_audit_logs`, `admin_mtproto_proxies`, `inbound_coefficients` and `user_external_resources` (FK-safe positions, counted in the completeness report).
- Restore keeps installer/updater-owned `.env` keys (`IDONTPANEL_*`, `IDONT_*`: image tag, ports, backup root, source dir) from the installed panel, so an older backup can no longer downgrade the image or change published ports.
- Auto-discovery and `install.sh` also find the legacy `/opt/pasarguardpro` and `/var/lib/pasarguardpro` paths that the panel installer falls back to.

## 1.5.20 — Backup layout aliases and SSL path fix

- Backups that ship the panel data as `pasarguard_data/` and the dump as `db_dump/` are now recognised (same as `var/lib/pasarguard/` and `pg_dump/`).
- `certs/` and `templates/` are picked deterministically from the panel data folder; node-side folders (`pg_node_data/`, `pg_node_opt/`) are never used as panel assets.
- If the cert/key referenced by `.env` resolve outside the panel data dir, they are copied into `certs/` so the container always sees a valid `UVICORN_SSL_*` path.

## 1.5.19 — Destination credentials and data safety

- Fix "SASL authentication failed": same-engine PostgreSQL/TimescaleDB restores keep the installed DB_USER, DB_PASSWORD and DB_NAME.
- Load source dumps into the destination database, including multi-database backups.
- Source encryption key now follows the migrated data.
- Keep destination-only .env settings and intentional loopback binds.
- Never delete a database directory that is unknown, shared with the original panel, or not snapshotted.
- Keep the recovery marker unless the panel is in a known state; skip rollback when nothing changed; restore docker-compose.yml on rollback.

## 1.5.17 — IDONT-PANEL destination credential and path-aware auth recovery

- Root-cause fix: when a PasarGuard source backup contributes legacy `POSTGRES_USER`, `POSTGRES_PASSWORD`, or `POSTGRES_DB` values to the destination `.env`, IDONT-PANEL's installer-owned `DB_USER`, `DB_PASSWORD`, and `DB_NAME` remain authoritative.
- Fix direct-admin connection construction: IDONT-PANEL no longer falls back to a guessed `postgres` role when its configured application role is `idontpanel`.
- Discover common IDONT-PANEL host install/data path variants when explicit path overrides are not configured; preserve the canonical defaults when no existing layout is found.
- Fix target connection construction and final panel boot verification to use the destination role/password/database consistently.
- Remove the unverified `postgres` fallback from the final password-recovery call; only the configured destination role is attempted.
- Keep legacy PasarGuard behavior for non-IDONT installations and retain password candidates as diagnostic fallbacks, without letting stale source values outrank the destination install secret.
- Preserve the existing 1.5.16 `app.models` package-layout fix.
- Add regression tests for mixed source/destination `.env` files where stale PostgreSQL keys coexist with valid IDONT-PANEL settings.

## 1.5.15 — IDONT-PANEL TimescaleDB migration authentication and role safety

- Use IDONT-PANEL's installer-managed `DB_PASSWORD` as the canonical PostgreSQL/TimescaleDB target credential; do not let a stale source-backup `POSTGRES_PASSWORD` override it.
- Prefer the verified live database connection password when synchronizing roles and finalizing the panel environment.
- Remove implicit `postgres` role assumptions from role mutation and recovery paths; do not treat database names as login roles.
- Discover `pg_roles` before password changes and skip roles that do not exist. If discovery is unavailable, only the already-verified login role may be considered.
- Preserve the configured PgBouncer authentication mode (including SCRAM-SHA-256); migration no longer rewrites it to MD5. Recreate PgBouncer with finalized credentials and run an authentication probe.
- Keep the existing Alembic encryption-key env-file handoff and backup/data-copy validation behavior.
- Add regression tests for stale source credentials, absent `postgres` role, role discovery, and non-mutating PgBouncer SCRAM handling.
- Complete the active ITP-Migrator service/path namespace (`itp-migrator`, `/opt/itp-migrator`, `/var/lib/itp-migrator`); safely migrate old legacy directories and unit only when the new paths do not already exist.

## 1.5.14 — IDONT-PANEL PgBouncer SCRAM/SASL compatibility fix

- Align the IDONT-PANEL PgBouncer client authentication mode with the edoburu image's generated userlist format (`md5`).
- Keep PostgreSQL backend authentication/passwords unchanged; PgBouncer continues to use the configured DB credentials for PostgreSQL SCRAM connections.
- During restore credential healing, safely update only the `pgbouncer` service `AUTH_TYPE` in the installed compose file before recreating and probing PgBouncer.
- Fail closed if the expected PgBouncer compose service/config cannot be identified; never log database passwords or userlist contents.
- Add regression tests for scoped compose editing and idempotence.

## 1.5.13 — IDONT-PANEL Alembic encryption environment fix

- Pass the persistent destination `PASARGUARD_ENCRYPTION_KEY` into every one-shot Alembic container using a permission-restricted, key-only temporary env file.
- Validate the key against the Fernet URL-safe base64 format before starting Docker; never generate or rotate it in the Alembic runner.
- Remove the temporary secret file after every success or failure path.
- Keep the Alembic container environment aligned with IDONT-PANEL `config.py` / `secure_types.py`.

# Changelog

## 1.5.11
- Fix original PasarGuard Migration Center uploads: resolve and validate the uploaded `bundle_zip` archive from `upload_bundle_id` instead of requiring a standalone `upload_id`.
- Pass the original uploaded ZIP to the hardened PasarGuard analyzer and restore pipeline; never mistake the extracted bundle workspace for a ZIP archive.
- Allow the shared restore pipeline to run from a validated migration bundle without indexing a missing standalone upload ID.
- Preserve the existing standalone `upload_id` flow for legacy and direct uploads.

## 1.5.10
- Enable every supported IDONT-PANEL source-to-target database pairing, including MySQL/MariaDB/PostgreSQL/TimescaleDB → SQLite.
- Resolve SQLite as an embedded target from the installed IDONT-PANEL `SQLALCHEMY_DATABASE_URL`; do not attempt Docker-service credential probing for SQLite.
- Preserve the exact installed SQLite target path in schema creation and universal copy. Map the host `/var/lib/idontpanel` volume to IDONT-PANEL's container-internal `/var/lib/pasarguard` path for Alembic and panel configuration.
- Create a WAL-safe SQLite pre-wipe snapshot with SQLite's backup API before replacing an existing target database.
- Rebrand the migration wizard's destination, install guide, owner CLI command, target paths, and localized destination labels to IDONT-PANEL.

## 1.5.9
- Align default destination paths and installer service environment with IDONT-PANEL 0.6.1 (`/opt/idontpanel`, `/var/lib/idontpanel`), while preserving legacy IDONT-PANEL overrides.
- Recognize IDONT-PANEL backup bundles as IDONT-PANEL-compatible restore archives.
- Preserve IDONT-specific environment settings and the installed encryption key when restoring older source backups.
- Overlay backup certificates/templates without deleting destination-only files.
- Include IDONT-specific admin host preferences, node inbound policies, WARP profiles, and node usage detail tables in compatible database transfers/restores.
- Keep existing Node record migration behavior and leave upstream source-panel adapters unchanged.


## 1.5.8
- Fixed quick-install bootstrap to download the complete source archive from `durwinam/ITP-Migrator` using the canonical codeload URL with GitHub archive fallback.
- Removed the dependency on a legacy `PGP-Bridge-*` archive directory name; bootstrap now locates and validates the actual `app/main.py`, `requirements.txt`, and `install.sh` tree.
- Updated product version, installer output, frontend version/cache-busting markers, and all three README languages.
- Preserved legacy service, state, install, and backup paths plus `PGP_BRIDGE_` environment fallbacks for in-place upgrades.

## 1.5.8
- Release version promoted from development builds to stable version `v1.5.8`.
- Reworked Persian, English and Russian README files with project overview, installation menu, migration scope, security notes and quick-install command.
- Added ITP-Migrator repository and Telegram links to project documentation.
- Updated in-panel repository links and set the in-panel footer copyright to `Durwinam` only.
- Updated application version and frontend cache-busting markers to `1.5.8`.

## 1.5.6-dev
- Fix panel access URLs: use the detected public IPv4 and HTTP when SSL is not configured; never direct remote browsers to 127.0.0.1.
- Improve public IPv4 detection for direct-IP and NAT-based VPS deployments.
- Normalize migrated loopback-only UVICORN_HOST to 0.0.0.0 so the panel can accept external connections.
- Update the post-migration guide with firewall, Docker bind, NAT, and HTTP security checks.


## 1.5.5-dev
- Rotate to a new random HTTP port on every install/update unless an explicit port is supplied; this prevents legacy port 6000 from being silently retained.
- Make the interactive port prompt default to the newly selected random port, not the previous systemd port.
- Keep the selected port synchronized across systemd environment, Uvicorn command, local health check, and printed browser URL.
- Print an explicit release marker and verified listening port in the final installation summary.
- Ask interactively for the public IP/hostname if automatic public-IP discovery fails; never fabricate a public URL from a private interface.

## 1.5.4-dev
- Updated diagnostics to use the exact token path and configured systemd port instead of assuming port 6000.
- Fresh installs choose an available random HTTP port instead of defaulting to 6000; existing installs retain their configured port during updates.
- Hardened port bind retry and secret-path self-tests.

## 1.5.12 — PasarGuard login and encryption-key migration hardening

- Generate a Fernet-compatible destination encryption key before writing the merged environment when neither the installed environment nor source backup provides one; preserve valid existing keys and reject malformed keys without rotating them.
- Ensure admin roles are copied before admins and are included in strict completeness and post-copy verification.
- Add regression coverage for bcrypt `$2b$12$` admin hashes used by the supplied original PasarGuard backup and IDONT-PANEL authentication.
- Original PasarGuard backups without WARP/proxy-profile tables remain supported; no synthetic WARP/proxy profile records are created. Imported Node API credentials are still encrypted by the target panel migration.
