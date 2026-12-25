# ITP-Migrator 1.5.16 — models package/import repair

The application previously shipped `app/models.py` while optional migration paths
imported `app.models.group`, `app.models.proxy`, and `app.models.user`. A stale
`app/models/` directory left by ZIP extraction could shadow the module and omit
request models such as `BackupCleanupRequest`, preventing Uvicorn from importing
`app.main`.

The release uses a consistent `app/models/__init__.py` package layout and adds a
regression test for the request models imported by `app.main`. Existing optional
submodules can now live under the same package path.
