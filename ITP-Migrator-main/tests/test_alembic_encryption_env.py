import asyncio
from pathlib import Path

import pytest

from app.services import pasarguard_ops as ops


VALID_KEY = "MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA="


def test_reads_persistent_panel_key_with_compose_spacing(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text(f'OTHER=value\nPASARGUARD_ENCRYPTION_KEY = "{VALID_KEY}"\n')
    monkeypatch.setattr(ops, "PASARGUARD_ENV", env)
    assert ops._read_idont_panel_encryption_key() == VALID_KEY


def test_missing_or_invalid_panel_key_fails_before_docker(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("DATABASE_URL=postgresql://example\n")
    monkeypatch.setattr(ops, "PASARGUARD_ENV", env)
    with pytest.raises(RuntimeError, match="PASARGUARD_ENCRYPTION_KEY is missing"):
        ops._read_idont_panel_encryption_key()
    env.write_text("PASARGUARD_ENCRYPTION_KEY=not-a-fernet-key\n")
    with pytest.raises(RuntimeError, match="not a valid Fernet key"):
        ops._read_idont_panel_encryption_key()


def test_alembic_container_receives_key_only_env_file_and_file_is_removed(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text(f'PASARGUARD_ENCRYPTION_KEY="{VALID_KEY}"\nDATABASE_PASSWORD=do-not-forward\n')
    monkeypatch.setattr(ops, "PASARGUARD_ENV", env)
    monkeypatch.setattr(ops, "PASARGUARD_DATA", tmp_path / "data")
    monkeypatch.setattr(ops, "resolve_pasarguard_image", lambda: "idont/panel:test")
    monkeypatch.setattr(ops, "get_target_connection", lambda _p: {"user": "idontpanel", "database": "timescaledb"})
    monkeypatch.setattr(ops, "migration_port", lambda *_a: "5432")

    class Job:
        progress = 0
        def log(self, _message):
            pass
        def set_progress(self, *_args):
            pass

    class Migrator:
        params = {"target_db": "timescaledb"}
        job = Job()
        captured = None
        async def _run_cmd(self, cmd, timeout):
            self.captured = list(cmd)
            env_path = Path(cmd[cmd.index("--env-file") + 1])
            assert env_path.exists()
            assert env_path.read_text() == f"PASARGUARD_ENCRYPTION_KEY={VALID_KEY}\n"
            assert "DATABASE_PASSWORD" not in env_path.read_text()
            return True, "ok"

    migrator = Migrator()
    ok, output = asyncio.run(ops._run_pasarguard_alembic_once(
        migrator, "upgrade", "head", url="postgresql+asyncpg://u:p@db:5432/db",
        net_args=["--network", "host"], label="test", attempt_timeout=10,
    ))
    assert ok and output == "ok"
    env_path = Path(migrator.captured[migrator.captured.index("--env-file") + 1])
    assert not env_path.exists()
