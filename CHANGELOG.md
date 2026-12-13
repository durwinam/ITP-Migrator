# Changelog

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
