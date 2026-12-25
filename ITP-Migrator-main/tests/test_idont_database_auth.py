from app.services.db_auth import (
    postgres_admin_users,
    postgres_password_candidates,
    postgres_role_candidates,
)


def test_idont_db_password_wins_over_stale_pasarguard_postgres_password() -> None:
    env = (
        "IDONTPANEL_IMAGE=idont/panel:0.6.1\n"
        "DB_USER=idontpanel\n"
        "DB_PASSWORD=target-install-password\n"
        "POSTGRES_PASSWORD=stale-source-backup-password\n"
        "SQLALCHEMY_DATABASE_URL=postgresql+asyncpg://idontpanel:target-install-password@127.0.0.1:6432/idontpanel\n"
    )
    candidates = postgres_password_candidates(env)
    assert candidates[0] == "target-install-password"
    assert "stale-source-backup-password" in candidates


def test_idont_db_layout_without_brand_marker_uses_db_password_first() -> None:
    env = (
        "DB_USER=idontpanel\n"
        "DB_PASSWORD=target-password\n"
        "POSTGRES_PASSWORD=old-backup-password\n"
    )
    assert postgres_password_candidates(env)[0] == "target-password"


def test_postgres_admin_users_does_not_invent_postgres_role() -> None:
    assert postgres_admin_users("DB_NAME=idontpanel\n") == []
    assert postgres_admin_users("DB_USER=idontpanel\n") == ["idontpanel"]


def test_role_candidates_can_exclude_guessed_roles_and_database_names() -> None:
    env = (
        "DB_USER=idontpanel\n"
        "DB_NAME=idontpanel_db\n"
        "SQLALCHEMY_DATABASE_URL=postgresql+asyncpg://idontpanel:pw@127.0.0.1:6432/idontpanel_db\n"
    )
    roles = postgres_role_candidates(
        env,
        include_postgres_fallback=False,
        include_database_names=False,
    )
    assert roles == ["idontpanel"]
    assert "postgres" not in roles
    assert "idontpanel_db" not in roles


def test_idont_role_candidates_never_include_implicit_postgres_or_database_name() -> None:
    env = (
        "DB_USER=idontpanel\n"
        "DB_NAME=idontpanel_db\n"
        "SQLALCHEMY_DATABASE_URL=postgresql+asyncpg://idontpanel:pw@127.0.0.1:6432/idontpanel_db\n"
    )
    roles = postgres_role_candidates(
        env,
        include_postgres_fallback=False,
        include_database_names=False,
    )
    assert roles == ["idontpanel"]


def test_pg_restore_role_sync_uses_only_verified_existing_roles(monkeypatch) -> None:
    import asyncio
    from app.services import pg_restore

    calls = []

    async def fake_read_init_env(job, service):
        return {"POSTGRES_USER": "idontpanel", "POSTGRES_DB": "idontpanel_db"}

    async def fake_psql(job, service, *, user, password, database, sql, timeout):
        calls.append((user, database, sql))
        if sql == "SELECT rolname FROM pg_roles;":
            return True, "idontpanel\n"
        if sql.startswith('ALTER ROLE "idontpanel"'):
            return True, "ALTER ROLE"
        raise AssertionError(f"Unexpected SQL: {sql}")

    async def fake_run(job, cmd, cwd=None, timeout=600, quiet=False):
        raise AssertionError(f"Unexpected fallback command: {cmd}")

    monkeypatch.setattr(pg_restore, "_read_pg_container_init_env", fake_read_init_env)
    monkeypatch.setattr(pg_restore, "_psql_in_db_container", fake_psql)
    monkeypatch.setattr(pg_restore, "_run", fake_run)

    class Job:
        def log(self, message):
            pass

    asyncio.run(pg_restore._sync_pg_role_passwords(
        Job(), "timescaledb", "target-password", "idontpanel", "idontpanel_db",
    ))

    alter_statements = [sql for _, _, sql in calls if sql.startswith("ALTER ROLE")]
    assert alter_statements == [
        'ALTER ROLE "idontpanel" WITH PASSWORD \'target-password\';'
    ]
    assert all('"postgres"' not in sql for _, _, sql in calls)


def test_idont_panel_admin_connection_ignores_stale_pasarguard_postgres_vars() -> None:
    from app.services.env_migration import get_pasarguard_admin_connection

    env = (
        "IDONTPANEL_IMAGE=idont/panel:0.6.1\n"
        "DB_USER=idontpanel\n"
        "DB_PASSWORD=live-install-password\n"
        "DB_NAME=idontpanel\n"
        "POSTGRES_USER=postgres\n"
        "POSTGRES_PASSWORD=stale-source-password\n"
        "POSTGRES_DB=pasarguard\n"
        "SQLALCHEMY_DATABASE_URL=postgresql+asyncpg://idontpanel:live-install-password@127.0.0.1:6432/idontpanel\n"
    )
    conn = get_pasarguard_admin_connection("timescaledb", env_text=env)
    assert conn["user"] == "idontpanel"
    assert conn["password"] == "live-install-password"
    assert conn["database"] == "idontpanel"
    assert conn["port"] == "5432"


def test_idont_password_candidates_keep_db_password_first_even_with_legacy_postgres_user() -> None:
    env = (
        "IDONTPANEL_IMAGE=idont/panel:0.6.1\n"
        "DB_USER=idontpanel\n"
        "DB_PASSWORD=live-install-password\n"
        "POSTGRES_USER=postgres\n"
        "POSTGRES_PASSWORD=stale-source-password\n"
        "SQLALCHEMY_DATABASE_URL=postgresql+asyncpg://idontpanel:live-install-password@127.0.0.1:6432/idontpanel\n"
    )
    assert postgres_password_candidates(env)[0] == "live-install-password"
    assert postgres_admin_users(env)[0] == "idontpanel"


def test_idont_target_connection_prefers_installer_db_fields_over_legacy_backup_fields() -> None:
    from app.services.env_migration import get_pasarguard_target_connection

    env = (
        "IDONTPANEL_IMAGE=idont/panel:0.6.1\n"
        "DB_USER=idontpanel\n"
        "DB_PASSWORD=live-install-password\n"
        "DB_NAME=idontpanel\n"
        "POSTGRES_USER=postgres\n"
        "POSTGRES_PASSWORD=stale-source-password\n"
        "POSTGRES_DB=pasarguard\n"
        "SQLALCHEMY_DATABASE_URL=postgresql+asyncpg://idontpanel:live-install-password@127.0.0.1:6432/idontpanel\n"
    )
    conn = get_pasarguard_target_connection("timescaledb", env_text=env)
    assert conn["user"] == "idontpanel"
    assert conn["password"] == "live-install-password"
    assert conn["database"] == "idontpanel"
    assert conn["port"] == "6432"



def test_idont_panel_path_discovery_honors_explicit_override(monkeypatch, tmp_path) -> None:
    from app.config import _discover_idont_panel_dir

    expected = tmp_path / "custom-idont-install"
    monkeypatch.setenv("ITP_MIGRATOR_IDONT_PANEL_DIR", str(expected))
    monkeypatch.delenv("PG_MIGRATOR_IDONT_PANEL_DIR", raising=False)
    monkeypatch.delenv("PG_MIGRATOR_PASARGUARD_DIR", raising=False)
    assert _discover_idont_panel_dir() == expected


def test_env_migration_candidates_prefer_idont_db_password_over_stale_legacy_value() -> None:
    from app.services.env_migration import (
        extract_env_password_candidates, migration_primary_key, pick_primary_env_password,
    )

    env = (
        "IDONTPANEL_IMAGE=idont/panel:0.6.1\n"
        "DB_USER=idontpanel\n"
        "DB_PASSWORD=live-target-password\n"
        "POSTGRES_USER=postgres\n"
        "POSTGRES_PASSWORD=stale-source-password\n"
    )
    candidates = extract_env_password_candidates(env, "timescaledb")
    assert migration_primary_key(candidates, "timescaledb") == "DB_PASSWORD"
    assert pick_primary_env_password(candidates, "timescaledb") == "live-target-password"


def test_legacy_pasarguard_source_keeps_postgres_password_priority() -> None:
    from app.services.env_migration import extract_env_password_candidates, pick_primary_env_password

    env = (
        "POSTGRES_USER=postgres\n"
        "POSTGRES_PASSWORD=source-backup-password\n"
        "DB_PASSWORD=legacy-secondary-password\n"
    )
    candidates = extract_env_password_candidates(env, "timescaledb")
    assert candidates[0]["key"] == "POSTGRES_PASSWORD"
    assert pick_primary_env_password(candidates, "timescaledb") == "source-backup-password"
