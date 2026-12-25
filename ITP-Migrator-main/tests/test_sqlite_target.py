import asyncio
import sqlite3

import app.services.native_migration.cross_db as cross_db


class _Job:
    job_id = "sqlite-test"

    def log(self, _message):
        pass


class _Migrator:
    def __init__(self, path):
        self.params = {
            "source_db": "timescaledb",
            "target_db": "sqlite",
            "_resolved_target_conn": {"db_type": "sqlite", "sqlite_path": str(path)},
        }
        self.job = _Job()


def test_sqlite_target_preparation_uses_installed_path(tmp_path):
    path = tmp_path / "custom" / "idont-panel.sqlite3"
    migrator = _Migrator(path)

    asyncio.run(cross_db._prepare_target_for_migration(migrator, "sqlite"))

    assert path.parent.is_dir()
    assert migrator.params["target_db"] == "sqlite"
    assert migrator.params["_resolved_target_conn"]["sqlite_path"] == str(path)


def test_sqlite_snapshot_is_wal_safe_and_reset_keeps_recovery_copy(tmp_path, monkeypatch):
    path = tmp_path / "idont-panel.sqlite3"
    backup_dir = tmp_path / "backups"
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("CREATE TABLE important (id INTEGER PRIMARY KEY, value TEXT)")
    conn.execute("INSERT INTO important(value) VALUES ('preserve-me')")
    conn.commit()

    monkeypatch.setattr(cross_db, "BACKUP_DIR", backup_dir)
    migrator = _Migrator(path)
    snapshot = asyncio.run(cross_db._snapshot_target_before_wipe(migrator, "sqlite"))

    assert snapshot is not None and snapshot.exists()
    saved = sqlite3.connect(snapshot)
    try:
        assert saved.execute("SELECT value FROM important").fetchone()[0] == "preserve-me"
    finally:
        saved.close()

    asyncio.run(cross_db._reset_target_schema(migrator, "sqlite"))
    assert not path.exists()
    assert snapshot.exists()
    conn.close()


def test_empty_sqlite_file_does_not_block_safe_replacement(tmp_path, monkeypatch):
    path = tmp_path / "empty.sqlite3"
    path.touch()
    monkeypatch.setattr(cross_db, "BACKUP_DIR", tmp_path / "backups")
    migrator = _Migrator(path)

    snapshot = asyncio.run(cross_db._snapshot_target_before_wipe(migrator, "sqlite"))

    assert snapshot is None
    assert path.exists()


def test_idont_sqlite_env_container_path_maps_to_host_and_back(tmp_path, monkeypatch):
    import app.services.env_migration as env_migration
    import app.services.pasarguard_ops as pasarguard_ops

    data_dir = tmp_path / "idontpanel-data"
    data_dir.mkdir()
    monkeypatch.setattr(env_migration, "PASARGUARD_DATA", data_dir)
    monkeypatch.setattr(pasarguard_ops, "PASARGUARD_DATA", data_dir)
    env_text = (
        'SQLALCHEMY_DATABASE_URL = '
        '"sqlite+aiosqlite:////var/lib/pasarguard/db.sqlite3"\n'
    )

    conn = env_migration.get_pasarguard_target_connection("sqlite", env_text=env_text)
    assert conn["sqlite_path"] == str(data_dir / "db.sqlite3")
    assert env_migration.build_sqlalchemy_url_for_target("sqlite", env_text=env_text) == (
        "sqlite+aiosqlite:////var/lib/pasarguard/db.sqlite3"
    )
    params = {
        "target_db": "sqlite",
        "_resolved_target_conn": {
            "db_type": "sqlite",
            "sqlite_path": str(data_dir / "db.sqlite3"),
        },
    }
    assert pasarguard_ops.build_local_alembic_url(params) == (
        "sqlite+aiosqlite:////var/lib/pasarguard/db.sqlite3"
    )


def test_universal_copy_writes_to_resolved_sqlite_path(tmp_path, monkeypatch):
    import app.services.native_migration.universal_copy as universal_copy

    target_path = tmp_path / "non-default" / "idont.sqlite3"
    target_path.parent.mkdir()
    captured = {}

    class _Reader:
        def close(self):
            pass

    class _Writer:
        def close(self):
            pass

    monkeypatch.setattr(universal_copy, "get_source_connection", lambda _params: {})
    monkeypatch.setattr(universal_copy, "get_target_connection", lambda _params: {
        "db_type": "sqlite", "sqlite_path": str(target_path)
    })
    monkeypatch.setattr(universal_copy, "create_reader", lambda *_args: _Reader())
    def make_writer(db_type, conn, path):
        captured["db_type"] = db_type
        captured["path"] = path
        return _Writer()
    monkeypatch.setattr(universal_copy, "create_writer", make_writer)
    monkeypatch.setattr(universal_copy, "copy_tables_universal", lambda *_args, **_kwargs: ({}, {"has_gaps": False}))

    class _M:
        params = {}
        job = _Job()

    asyncio.run(universal_copy.copy_database_universal(
        _M(), "unused-source.sql", "postgresql", "sqlite", "head"
    ))
    assert captured == {"db_type": "sqlite", "path": str(target_path)}


def test_app_sqlalchemy_url_uses_idont_container_mount(tmp_path, monkeypatch):
    import app.services.db_credentials as db_credentials
    import app.services.env_migration as env_migration

    data_dir = tmp_path / "idontpanel-data"
    data_dir.mkdir()
    monkeypatch.setattr(db_credentials, "PASARGUARD_DATA", data_dir)
    monkeypatch.setattr(env_migration, "PASARGUARD_DATA", data_dir)
    params = {
        "target_db": "sqlite",
        "_resolved_target_conn": {
            "db_type": "sqlite",
            "sqlite_path": str(data_dir / "db.sqlite3"),
        },
    }
    assert db_credentials.build_app_sqlalchemy_url(params) == (
        "sqlite+aiosqlite:////var/lib/pasarguard/db.sqlite3"
    )
