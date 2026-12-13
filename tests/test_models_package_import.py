from app.models import BackupCleanupRequest, MigrationRequest, PasarguardRestoreRequest


def test_models_package_exports_main_request_models():
    assert BackupCleanupRequest(upload_id="test").upload_id == "test"
    assert MigrationRequest(source_panel="x", source_db="sqlite", target_db="postgres").source_panel == "x"
    assert PasarguardRestoreRequest(upload_id="test").upload_id == "test"
