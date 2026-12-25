from pathlib import Path

from app.services.db_auth import _align_pgbouncer_auth_type


def test_pgbouncer_auth_mode_is_preserved_for_idont_scram(tmp_path: Path) -> None:
    compose = tmp_path / "docker-compose.yml"
    source = (
        "services:\n"
        "  pasarguard:\n"
        "    image: idont/panel:0.6.1\n"
        "  pgbouncer:\n"
        "    image: edoburu/pgbouncer:latest\n"
        "    environment:\n"
        "      DB_PASSWORD: ${DB_PASSWORD}\n"
        "      AUTH_TYPE: scram-sha-256\n"
        "  timescaledb:\n"
        "    image: timescale/timescaledb:latest-pg17\n"
    )
    compose.write_text(source, encoding="utf-8")

    assert _align_pgbouncer_auth_type(compose)
    assert compose.read_text(encoding="utf-8") == source


def test_pgbouncer_auth_validation_is_idempotent_and_non_mutating(tmp_path: Path) -> None:
    compose = tmp_path / "docker-compose.yml"
    source = "services:\n  pgbouncer:\n    environment:\n      AUTH_TYPE: md5\n"
    compose.write_text(source, encoding="utf-8")
    assert _align_pgbouncer_auth_type(compose)
    assert compose.read_text(encoding="utf-8") == source


def test_pgbouncer_auth_validation_fails_closed_without_expected_service(tmp_path: Path) -> None:
    compose = tmp_path / "docker-compose.yml"
    source = "services:\n  postgres:\n    image: postgres:17\n"
    compose.write_text(source, encoding="utf-8")
    assert not _align_pgbouncer_auth_type(compose)
    assert compose.read_text(encoding="utf-8") == source


def test_pgbouncer_auth_validation_rejects_unknown_mode(tmp_path: Path) -> None:
    compose = tmp_path / "docker-compose.yml"
    compose.write_text(
        "services:\n  pgbouncer:\n    environment:\n      AUTH_TYPE: mystery\n",
        encoding="utf-8",
    )
    assert not _align_pgbouncer_auth_type(compose)
