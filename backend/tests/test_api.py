"""End-to-end API integration tests using isolated temporary DB and upload directory."""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app import config, database
from app.main import app
from app.routers import cvs as cvs_router
from app.services import store as store_service
from tests.generate_samples import generate_all


@pytest.fixture()
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    test_db = tmp_path / "test_cv.db"
    test_uploads = tmp_path / "uploads"
    test_uploads.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(config, "UPLOAD_DIR", test_uploads)
    monkeypatch.setattr(database, "DB_PATH", test_db)
    monkeypatch.setattr(cvs_router, "UPLOAD_DIR", test_uploads)
    monkeypatch.setattr(store_service, "DB_PATH", test_db)

    # Patch default argument references in get_connection / init_db / recalculate
    orig_get_conn = database.get_connection

    def _patched_conn(db_path: Path = test_db):
        return orig_get_conn(test_db)

    monkeypatch.setattr(database, "get_connection", _patched_conn)
    monkeypatch.setattr(cvs_router, "get_connection", _patched_conn)
    monkeypatch.setattr(store_service, "get_connection", _patched_conn)

    from app.routers import analysis as analysis_router

    monkeypatch.setattr(analysis_router, "get_connection", _patched_conn)

    database.init_db(test_db)
    with TestClient(app) as client:
        yield client, tmp_path


def test_full_cv_upload_analysis_review_and_report_flow(isolated_client):
    client, tmp_path = isolated_client
    samples_dir = tmp_path / "samples"
    generate_all(samples_dir)

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    files_to_upload = [
        ("files", ("john_doe_original.pdf", (samples_dir / "john_doe_original.pdf").read_bytes(), "application/pdf")),
        ("files", ("john_doe_copy.pdf", (samples_dir / "john_doe_copy.pdf").read_bytes(), "application/pdf")),
        ("files", ("john_doe_updated.docx", (samples_dir / "john_doe_updated.docx").read_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
        ("files", ("michael_chen_frontend.docx", (samples_dir / "michael_chen_frontend.docx").read_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
    ]
    upload_res = client.post("/api/cvs/upload", files=files_to_upload)
    assert upload_res.status_code == 200
    body = upload_res.json()
    assert body["uploaded_count"] == 4
    assert body["error_count"] == 0

    cvs_res = client.get("/api/cvs")
    assert cvs_res.status_code == 200
    assert len(cvs_res.json()) == 4

    pairs_res = client.get("/api/analysis/pairs")
    assert pairs_res.status_code == 200
    pairs = pairs_res.json()
    assert len(pairs) == 6  # 4 choose 2 = 6 pairs

    # Top pair should be the identical copy (100%)
    assert pairs[0]["similarity_score"] == 100.0
    assert pairs[0]["risk_level"] == "high"
    assert pairs[0]["is_flagged"] is True

    # Review a pair as confirmed_duplicate
    pair_id = pairs[0]["id"]
    review_res = client.patch(
        f"/api/analysis/pairs/{pair_id}/review",
        json={"review_status": "confirmed_duplicate", "reviewer_notes": "Exact duplicate"},
    )
    assert review_res.status_code == 200
    assert review_res.json()["review_status"] == "confirmed_duplicate"

    # Summary check
    summary_res = client.get("/api/analysis/summary")
    assert summary_res.status_code == 200
    assert summary_res.json()["confirmed_duplicates"] == 1

    # Download CSV, JSON, HTML reports
    for fmt in ("csv", "json", "html"):
        rep = client.get(f"/api/reports/download?format={fmt}")
        assert rep.status_code == 200
        assert len(rep.text) > 50
