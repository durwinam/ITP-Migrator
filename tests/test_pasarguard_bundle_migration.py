import asyncio
import json
from pathlib import Path

from app.services import upload_bundle
from app.services.migrators import pasarguard_to_pro
from app.services.native_migration.adapters import build_copy_report
from app.services.native_migration.universal_copy import _soft_tables_from_params
from app.services.migrators.base import MigrationJob


def test_bundle_zip_path_is_resolved_and_confined(tmp_path, monkeypatch):
    monkeypatch.setattr(upload_bundle, "BUNDLES_ROOT", tmp_path / "bundles")
    bundle_id = "test-bundle"
    bundle = upload_bundle.bundle_dir(bundle_id)
    bundle.mkdir(parents=True)
    archive = bundle / "slots" / "bundle_zip" / "backup.zip"
    archive.parent.mkdir(parents=True)
    archive.write_bytes(b"PK-test")
    (bundle / "manifest.json").write_text(json.dumps({
        "bundle_id": bundle_id,
        "slots": {"bundle_zip": {"ok": True, "path": str(archive)}},
    }))
    assert upload_bundle.get_bundle_zip_path(bundle_id) == archive.resolve()


def test_bundle_zip_path_rejects_path_outside_bundle(tmp_path, monkeypatch):
    monkeypatch.setattr(upload_bundle, "BUNDLES_ROOT", tmp_path / "bundles")
    bundle_id = "test-bundle"
    bundle = upload_bundle.bundle_dir(bundle_id)
    bundle.mkdir(parents=True)
    outside = tmp_path / "outside.zip"
    outside.write_bytes(b"PK-test")
    (bundle / "manifest.json").write_text(json.dumps({
        "bundle_id": bundle_id,
        "slots": {"bundle_zip": {"ok": True, "path": str(outside)}},
    }))
    try:
        upload_bundle.get_bundle_zip_path(bundle_id)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("outside archive path must be rejected")


def test_pasarguard_migrator_accepts_bundle_id(monkeypatch, tmp_path):
    archive = tmp_path / "original-pasarguard.zip"
    archive.write_bytes(b"PK-test")
    called = {}

    monkeypatch.setattr(pasarguard_to_pro, "is_pasarguard_installed", lambda: True)
    monkeypatch.setattr(upload_bundle, "get_bundle_zip_path", lambda bundle_id: archive)
    monkeypatch.setattr(
        pasarguard_to_pro, "analyze_pasarguard_backup",
        lambda **kwargs: {"ok": True, "source_family": "pasarguard", "installed_db": "timescaledb", "zip_path": str(archive)},
    )

    async def fake_restore(job, params, analysis):
        called["params"] = params
        called["analysis"] = analysis
        job.status = "success"
        job.result = {"copied": True}

    monkeypatch.setattr(pasarguard_to_pro, "_run_restore", fake_restore)
    job = MigrationJob()
    result = asyncio.run(pasarguard_to_pro.PasarguardToProMigrator(job, {}).run({
        "upload_bundle_id": "bundle-123",
        "target_db": "timescaledb",
    }))
    assert result["operation"] == "migration"
    assert called["analysis"]["zip_path"] == str(archive)
    assert called["params"]["skip_bad_user_rows"] is False
    assert called["params"]["_bridge_source"] == "original_pasarguard"


def test_pasarguard_association_tables_are_hard_complete():
    source = {"users_groups_association": 4, "inbounds_groups_association": 2}
    copied = {"users_groups_association": 0, "inbounds_groups_association": 0}
    hard = build_copy_report(source, copied)
    assert {x["table"] for x in hard["critical_incomplete"]} == set(source)

    # The original PasarGuard adapter forces skip_bad_user_rows=False.
    assert not _soft_tables_from_params({"skip_bad_user_rows": False})
