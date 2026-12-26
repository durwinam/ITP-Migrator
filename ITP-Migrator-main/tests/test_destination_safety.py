import asyncio
import base64
from pathlib import Path

import pytest

from app.services import pg_restore
from app.services.destination_guard import assert_safe_to_wipe, destination_identity

SOURCE_KEY = base64.urlsafe_b64encode(b"S" * 32).decode()
DEST_KEY = base64.urlsafe_b64encode(b"D" * 32).decode()
COMPOSE = "services:\n  timescaledb:\n    volumes:\n      - /var/lib/postgresql/{}:/var/lib/postgresql/data\n"


def test_destination_identity_prefers_installed_db_settings() -> None:
    env = "DB_USER=idontpanel\nDB_PASSWORD=new\nDB_NAME=idontpanel\nPOSTGRES_PASSWORD=old\n"
    assert destination_identity(env) == {"user": "idontpanel", "password": "new", "database": "idontpanel"}


def test_source_encryption_key_follows_the_data() -> None:
    env, _ = pg_restore._prepare_panel_encryption_key_env(
        f"PASARGUARD_ENCRYPTION_KEY={SOURCE_KEY}\n", f"PASARGUARD_ENCRYPTION_KEY={DEST_KEY}\n"
    )
    assert SOURCE_KEY in env and DEST_KEY not in env


def test_env_merge_keeps_destination_settings_and_loopback(tmp_path: Path, monkeypatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("")
    monkeypatch.setattr(pg_restore, "PASARGUARD_ENV", env_file)

    class Job:
        def log(self, message):
            pass

    asyncio.run(pg_restore._merge_env_after_restore(
        Job(), "UVICORN_HOST=127.0.0.1\n", "DEST_ONLY=1\n", {}, target_db="timescaledb"
    ))
    text = env_file.read_text()
    assert "DEST_ONLY" in text and "127.0.0.1" in text and "0.0.0.0" not in text


def test_wipe_refuses_directory_shared_with_original_panel(tmp_path: Path) -> None:
    source, dest = tmp_path / "source", tmp_path / "dest"
    source.mkdir()
    dest.mkdir()
    (source / "docker-compose.yml").write_text(COMPOSE.format("pasarguard"))
    with pytest.raises(RuntimeError):
        assert_safe_to_wipe(COMPOSE.format("pasarguard"), source, dest)
    assert assert_safe_to_wipe(COMPOSE.format("idontpanel"), source, dest).name == "idontpanel"


def test_wipe_refuses_unknown_volume(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError):
        assert_safe_to_wipe("services:\n  timescaledb:\n    image: x\n", tmp_path, tmp_path)
