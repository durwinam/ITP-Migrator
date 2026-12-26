from app.panels import can_convert_databases
from app.services.native_migration.cross_db import migration_strategy

ENGINES = ("sqlite", "mysql", "mariadb", "postgresql", "timescaledb")


def test_all_supported_source_target_pairs_are_available():
    for source in ENGINES:
        for target in ENGINES:
            assert can_convert_databases(source, target) is True, (source, target)
            expected = "same_db" if source == target else "two_phase"
            assert migration_strategy(source, target) == expected, (source, target)


def test_unknown_engine_is_rejected():
    assert can_convert_databases("oracle", "sqlite") is False
    assert migration_strategy("oracle", "sqlite") == "unsupported"
