# ITP-Migrator v1.5.10 — universal IDONT-PANEL database target

## Scope
- Target panel source inspected: IDONT-PANEL 0.6.1 Security Hardened (2026-12-13).
- Migration behavior reference: PGClockMG source archive supplied for this project.
- Existing source-panel adapters and Node migration policy remain unchanged.

## Changes
- All five IDONT-PANEL-supported engines are accepted as source and target: SQLite, MySQL, MariaDB, PostgreSQL, and TimescaleDB.
- Cross-engine migration now permits server databases to migrate into an installed SQLite target.
- SQLite target resolution uses the exact database path from the installed IDONT-PANEL environment, not an assumed file path.
- SQLite target preparation bypasses server-container credential probing.
- Existing SQLite destination data is snapshotted with SQLite's online backup API (WAL-safe) before replacement; a failed/invalid snapshot blocks destructive replacement.
- Wizard destination identity, installation guide commands, owner CLI command, paths, and translated user-facing labels now identify IDONT-PANEL.
- Preserved the IDONT-PANEL host/container storage split: host `/var/lib/idontpanel` is mounted into the panel container as `/var/lib/pasarguard`; SQLite URLs, Alembic and Xray configuration use the container path.
- Added `admin_login_history` to ordered, strict, post-copy verification so the security audit history is not silently omitted.
- Historical internal compatibility identifiers such as `pasarguardpro` and legacy environment-variable names remain intact to preserve existing backup recognition and upgrade compatibility.

## Validation performed
- Python compileall passed.
- JavaScript syntax checks passed for app.js, wizard-flow.js, and i18n.js.
- Supported database strategy matrix passed for all 25 source/target combinations.
- SQLite target preparation unit smoke passed.
- Static schema comparison against the supplied IDONT-PANEL source found all 37 model tables either copied or intentionally skipped (no missing tables).
- SQLite WAL-safe pre-wipe snapshot and target reset smoke passed.

## Not performed
- No live VPS migration was run.
- No live MySQL, MariaDB, PostgreSQL, or TimescaleDB server integration test was run in this environment.
- Production use still requires a verified pre-migration safety backup and a test migration against a clone of the actual panel.
