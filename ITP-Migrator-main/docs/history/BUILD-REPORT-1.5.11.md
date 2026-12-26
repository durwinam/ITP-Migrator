# ITP-Migrator v1.5.11 — PasarGuard Bundle Migration Fix

## Scope
- Fixed Migration Center's full-backup bundle handoff for original PasarGuard migrations.
- Resolve the validated `bundle_zip` archive using `upload_bundle_id`; preserve the legacy direct `upload_id` path.
- Feed the original archive to the existing hardened analyzer and restore pipeline.
- Permit restore execution when the upload originated from a bundle and therefore has no standalone `upload_id`.
- Keep strict row-completeness behavior for original PasarGuard migration (`skip_bad_user_rows=False`), including users/groups and inbound/group association rows.

## Validation
- Python compileall: passed.
- Pytest: 12 passed.
- Actual supplied PasarGuard ZIP analysis: source family `pasarguard`, database engine `timescaledb`, layout `multi`, dump `db-001.sql`.
- Actual dump counts: admins=2, users=3, groups=2, inbounds=2, hosts=2, nodes=1, settings=1, users_groups_association=4, inbounds_groups_association=2, core_configs=2.
- Backup analyzer reports TimescaleDB 2.32.3 and minimum catalog requirement 2.29.0.

## Important test boundary
No live VPS migration was run. A successful production migration still requires the installed IDONT-PANEL instance, its actual database engine, Docker services, and post-migration health verification. The supplied archive contains credentials and a private key; rotate exposed secrets after testing.
