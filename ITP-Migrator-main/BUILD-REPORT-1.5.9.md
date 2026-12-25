# ITP-Migrator v1.5.9 — IDONT-PANEL compatibility patch

## Scope
- Target panel: IDONT-PANEL 0.6.1 Security Hardened (2026-12-13).
- Upstream behavior reference: PGClockMG.
- No changes to the existing source-panel adapters or Node record migration policy.

## Changes
- Default target host paths now match IDONT-PANEL: `/opt/idontpanel` and `/var/lib/idontpanel`; explicit legacy PasarGuardPro path overrides remain supported.
- Installer exports the explicit IDONT target paths to the systemd service.
- IDONT-PANEL backups are classified as PasarGuardPro-compatible restore bundles.
- Database table order now includes IDONT-specific admin host preferences, node inbound policies, encrypted WARP profiles, inbound usage history, counter snapshots, and persistent usage fractions when present in the source.
- Restore retains the destination encryption key and IDONT-prefixed environment settings omitted by older source backups.
- Certificates and templates are merged into the target instead of deleting destination-only files.

## Validation performed
- Python compilation for all project Python files.
- `bash -n` for the installer.
- ZIP integrity check for source inputs and output.
- Static check that all added table names exist in the supplied IDONT-PANEL schema.

## Not performed
- No live VPS installation, database migration, backup restore, Docker build, or cross-database integration test was run.
- A production restore should only be attempted after a verified pre-restore safety backup and a test restore on a clone.
