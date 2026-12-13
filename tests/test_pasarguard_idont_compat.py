from __future__ import annotations

import re

import pytest

from app.services.native_migration.copy_core import (
    MIGRATION_ABORT_IF_ZERO,
    STRICT_COMPLETE_TABLES,
    TABLE_ORDER,
    VERIFY_TABLES,
)
from app.services.pg_restore import _prepare_panel_encryption_key_env
from app.services.env_migration import read_env_var
from app.services.sql_dump_counts import RESTORE_COUNT_TABLES


def test_admin_roles_are_copied_before_admin_accounts_and_verified() -> None:
    assert TABLE_ORDER.index("admin_roles") < TABLE_ORDER.index("admins")
    assert "admin_roles" in STRICT_COMPLETE_TABLES
    assert "admin_roles" in MIGRATION_ABORT_IF_ZERO
    assert "admin_roles" in VERIFY_TABLES
    assert "admin_roles" in RESTORE_COUNT_TABLES
    assert "admins" in STRICT_COMPLETE_TABLES


def test_pasarguard_bcrypt_cost_12_hash_shape_fits_idont_schema() -> None:
    # PasarGuard uses bcrypt $2b$12$ hashes; IDONT-PANEL validates with
    # bcrypt.checkpw and stores hashes in VARCHAR(128), so migration must
    # preserve the hash string verbatim rather than re-hash/reset passwords.
    sample_hash = "$2b$12$wS0NgIClFV/USqA7FQRSIO8nfIM0/VIawVuKPwvcqelu9PNmpuboG"
    assert re.fullmatch(r"\$2[aby]\$12\$[./A-Za-z0-9]{53}", sample_hash)
    assert len(sample_hash) == 60 and len(sample_hash) <= 128


def test_encryption_key_preflight_generates_and_preserves_key() -> None:
    generated_env, source = _prepare_panel_encryption_key_env("", "")
    key = read_env_var(generated_env, "PASARGUARD_ENCRYPTION_KEY")
    assert source == "newly generated destination key"
    assert key and re.fullmatch(r"[A-Za-z0-9_-]{43}=", key)

    preserved_env, source = _prepare_panel_encryption_key_env("", generated_env)
    assert source == "existing destination key"
    assert read_env_var(preserved_env, "PASARGUARD_ENCRYPTION_KEY") == key


def test_encryption_key_preflight_rejects_invalid_existing_key() -> None:
    with pytest.raises(RuntimeError, match="installed IDONT-PANEL.*invalid"):
        _prepare_panel_encryption_key_env("", 'PASARGUARD_ENCRYPTION_KEY="not-a-fernet-key"\n')
