"""API router for CV upload, listing, inspection, and deletion."""

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES, UPLOAD_DIR
from app.database import get_connection
from app.models import CVDetail, CVSummary, UploadResponse, UploadResultItem
from app.services.extractor import extract_text
from app.services.parser import parse_candidate_info
from app.services.similarity import normalize_text
from app.services.store import recalculate_all_similarities, row_to_cv_dict

router = APIRouter(prefix="/api/cvs", tags=["CVs"])


@router.post("/upload", response_model=UploadResponse)
async def upload_cvs(files: list[UploadFile] = File(...)):
    """Upload multiple PDF or DOCX CVs, extract candidate info, and update similarity scores."""
    results: list[UploadResultItem] = []
    uploaded_count = 0
    error_count = 0

    for file in files:
        filename = file.filename or "unnamed"
        suffix = Path(filename).suffix.lower()

        if suffix not in ALLOWED_EXTENSIONS:
            error_count += 1
            results.append(
                UploadResultItem(
                    filename=filename,
                    status="error",
                    error=f"Unsupported file type '{suffix}'. Only .pdf and .docx are allowed.",
                )
            )
            continue

        content = await file.read()
        if len(content) > MAX_FILE_SIZE_BYTES:
            error_count += 1
            results.append(
                UploadResultItem(
                    filename=filename,
                    status="error",
                    error="File exceeds 15 MB size limit.",
                )
            )
            continue

        stored_filename = f"{uuid.uuid4().hex}{suffix}"
        dest_path = UPLOAD_DIR / stored_filename
        dest_path.write_bytes(content)

        try:
            raw_text = extract_text(dest_path)
            parsed = parse_candidate_info(raw_text, filename)
            normalized = normalize_text(raw_text)
            file_hash = hashlib.sha256(content).hexdigest()
            uploaded_at = datetime.now(timezone.utc).isoformat()

            with get_connection() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO cvs (
                        filename, stored_filename, file_type, file_size, file_hash,
                        raw_text, normalized_text, candidate_name, email, phone,
                        links, skills, word_count, uploaded_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        filename,
                        stored_filename,
                        suffix.lstrip("."),
                        len(content),
                        file_hash,
                        raw_text,
                        normalized,
                        parsed["candidate_name"],
                        parsed["email"],
                        parsed["phone"],
                        json.dumps(parsed["links"]),
                        json.dumps(parsed["skills"]),
                        parsed["word_count"],
                        uploaded_at,
                    ),
                )
                cv_id = cursor.lastrowid
                row = conn.execute("SELECT * FROM cvs WHERE id = ?", (cv_id,)).fetchone()

            uploaded_count += 1
            results.append(
                UploadResultItem(
                    filename=filename,
                    status="uploaded",
                    cv=CVSummary(**row_to_cv_dict(row)),
                )
            )
        except Exception as exc:
            dest_path.unlink(missing_ok=True)
            error_count += 1
            results.append(
                UploadResultItem(
                    filename=filename,
                    status="error",
                    error=str(exc),
                )
            )

    if uploaded_count > 0:
        recalculate_all_similarities()

    return UploadResponse(
        uploaded_count=uploaded_count,
        error_count=error_count,
        results=results,
    )


@router.get("", response_model=list[CVSummary])
def list_cvs():
    """List all uploaded CVs."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM cvs ORDER BY id DESC").fetchall()
        return [CVSummary(**row_to_cv_dict(r)) for r in rows]


@router.get("/{cv_id}", response_model=CVDetail)
def get_cv(cv_id: int):
    """Retrieve full extracted text and metadata for a single CV."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM cvs WHERE id = ?", (cv_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="CV not found")
        return CVDetail(**row_to_cv_dict(row, include_text=True))


@router.delete("/{cv_id}")
def delete_cv(cv_id: int):
    """Delete a CV, its stored file, and recalculate remaining similarities."""
    with get_connection() as conn:
        row = conn.execute("SELECT stored_filename FROM cvs WHERE id = ?", (cv_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="CV not found")
        stored_path = UPLOAD_DIR / row["stored_filename"]
        conn.execute("DELETE FROM cvs WHERE id = ?", (cv_id,))

    stored_path.unlink(missing_ok=True)
    recalculate_all_similarities()
    return {"deleted": True, "id": cv_id}
