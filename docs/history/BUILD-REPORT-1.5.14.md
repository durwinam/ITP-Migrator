# ITP-Migrator 1.5.14 — IDONT-PANEL PgBouncer authentication compatibility

## Root-cause analysis

The supplied IDONT-PANEL 0.6.1 installer generates an `edoburu/pgbouncer:latest` service and sets `AUTH_TYPE: scram-sha-256`. The edoburu entrypoint creates `/etc/pgbouncer/userlist.txt` from `DB_USER`/`DB_PASSWORD`; its implementation stores the password as plaintext when `AUTH_TYPE` is `scram-sha-256`, and as a PostgreSQL MD5 verifier when `AUTH_TYPE` is `md5`. The Migrator previously synchronized PostgreSQL roles and recreated PgBouncer, but it did not align this client-auth mode with the generated userlist and did not verify/repair the mode in the installed Compose file. Consequently the panel's `asyncpg` client repeatedly received `SASL authentication failed` on the PgBouncer listener even after the container was recreated.

## Changes

- Use `AUTH_TYPE: md5` for the IDONT-PANEL PgBouncer client-auth layer in the installer.
- Before Migrator recreates PgBouncer after credential synchronization, safely update only the `pgbouncer` service's `AUTH_TYPE` in the installed Compose file to `md5`.
- Leave PostgreSQL's own password authentication and role password unchanged; PgBouncer continues to use `DB_PASSWORD` for its backend connection to PostgreSQL, including PostgreSQL 17 SCRAM authentication.
- Fail closed if the expected PgBouncer service or AUTH_TYPE entry cannot be identified.
- Never print database passwords or userlist contents.
- Add regression tests for scoped Compose edits, idempotence, and fail-closed behavior.

## Validation

- Python compileall: passed.
- Pytest: 22 passed.
- ITP-Migrator installer Bash syntax: passed.
- IDONT-PANEL installer Bash syntax: passed.
- ZIP integrity: checked after packaging.

## Not claimed

No live VPS/Docker migration or live PgBouncer handshake was run in this build environment. The patch addresses the source-level incompatibility identified from the supplied IDONT-PANEL installer, edoburu's documented entrypoint behavior, and the VPS log. A live deployment test remains necessary.
