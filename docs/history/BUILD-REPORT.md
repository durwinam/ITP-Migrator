# ITP-Migrator 1.3.0-dev — Build & Verification Report

## Changes

1. Panel access URL behavior now follows PGClockMG's `app/services/pg_access.py` selection logic:
   - SSL enabled: `https://<host>:<port><dashboard_path>`.
   - No SSL and no explicit domain/preferred host: `http://127.0.0.1:<port><dashboard_path>` plus SSH tunnel instructions.
   - Explicit domain/preferred host: HTTPS URL, matching PGClockMG.
2. Frontend functions `resolveLoginUrl`, `goToPanel`, and `openInstalledPanel` restored from the PGClockMG source to avoid Bridge-specific empty URL handling and navigation divergence.
3. Config and backup path labels now point to PasarGuardPro (`/opt/pasarguardpro`), not the original `/opt/pasarguard` source.
4. Bridge systemd service remains configured with `--host 0.0.0.0`, default port `6000`.

## Verification

- Python compileall: passed.
- Bash syntax check for `install.sh`: passed.
- Node syntax checks for `wizard-flow.js` and `app.js`: passed.
- Focused tests: `13 passed` (`test_pg_access_dashboard_path.py`, `test_bridge_routing.py`, `test_bridge_installer.py`).
- Compared frontend access/navigation functions with PGClockMG source; restored functions are equivalent. Product-specific installation guide remains intentionally customized for PasarGuardPro.

## Important behavior note

This intentionally reproduces PGClockMG's no-SSL behavior. Without SSL and without an explicit domain/preferred host, the panel login URL is localhost and the operator must use the displayed SSH tunnel command. It is not a public-IP HTTP link. This is the upstream behavior the user requested. The Bridge web UI itself listens on `0.0.0.0:6000` and is reached via the server's public IP.

No live VPS deployment or migration was executed during this build.


## 1.5.15

See `BUILD-REPORT-1.5.15.md` for IDONT-PANEL TimescaleDB credential precedence, existing-role-only password synchronization, SCRAM preservation, PgBouncer authentication probing, ITP-Migrator path/service namespace migration, and validation scope.
