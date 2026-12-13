# ITP-Migrator 1.5.12 — Build report

## Scope
- Fix missing `PASARGUARD_ENCRYPTION_KEY` before IDONT-PANEL Alembic migrations.
- Preserve valid destination key; use valid source key only when destination key is absent; otherwise generate a fresh Fernet-compatible key. Invalid keys stop migration before environment replacement.
- Enforce copying and verification of `admin_roles` before/with `admins`.
- Verify original PasarGuard bcrypt hash format compatibility with IDONT-PANEL bcrypt authentication.
- No WARP or proxy profile data is expected from the supplied original PasarGuard backup; target schema migrations may create empty target-only tables.

## Important behavior
Admin usernames and bcrypt password hashes are transferred unchanged with the `admins` table; the `admin_roles` table is copied first to preserve owner/admin/operator role semantics. Existing password hashes are not reset or replaced.

## Validation status
Automated syntax and focused regression tests are run as part of packaging. A live VPS end-to-end migration and successful interactive login cannot be claimed from this build environment.
