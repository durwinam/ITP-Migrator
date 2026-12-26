# ITP-Migrator v1.5.8 — Build report

## Changes
- Quick installer points to `durwinam/ITP-Migrator` and uses the codeload archive URL, with GitHub archive fallback.
- Bootstrap discovers the source directory by locating `app/main.py`; it no longer assumes `PGP-Bridge-*` or a fixed archive folder prefix.
- Required source files are validated before invoking the full installer.
- Product version and cache-busting values updated to 1.5.8.
- README.md, README.en.md and README.ru.md aligned to ITP-Migrator v1.5.8.
- Legacy `/opt/pgp-bridge`, `/var/lib/pgp-bridge`, `/var/backups/pgp-bridge`, `pgp-bridge.service`, cookie naming and `PGP_BRIDGE_` environment fallbacks retained for upgrade compatibility.

## Validation
- `bash -n install.sh`
- Python compile check for project `.py` files
- JSON parse checks for JSON assets
- ZIP integrity test
- Static check for the new raw installer URL and archive URL

No live VPS installation or GitHub push was performed as part of this package build.

## Final packaging corrections
- Resolved the Persian README wording so the release consistently says ITP-Migrator instead of the legacy Bridge product label.
- Replaced remaining user-facing installer/UI/diagnostic messages that called the product Bridge.
- Kept legacy service, installation/state paths, cookie identifier, and PGP_BRIDGE_* environment fallbacks unchanged for existing installations.
- Kept migration API routes and inherited PGClockMG attribution/manifest identifiers unchanged.

## Additional checks performed for this package
- `bash -n install.sh` and `bash -n scripts/diagnose_web.sh`
- Python compilation: 68 source files
- JSON parsing: 2 files
- JavaScript syntax: `i18n.js` and `app.js`
- Conflict-marker scan across text source files
- ZIP integrity check

A live VPS installation, systemd activation, network download from GitHub, and migration/restore execution were not performed.
