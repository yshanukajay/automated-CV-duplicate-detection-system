"""Database helper queries and similarity persistence."""

import json
from pathlib import Path
from typing import Any

from app.config import DB_PATH, DEFAULT_HIGH_RISK_THRESHOLD, DEFAULT_REVIEW_THRESHOLD
from app.database import get_connection
from app.services.similarity import compute_pairwise_similarities


def row_to_cv_dict(row: Any, include_text: bool = False) -> dict[str, Any]:
    """Convert a SQLite cv row into a dictionary."""
    data = {
        "id": row["id"],
        "filename": row["filename"],
        "file_type": row["file_type"],
        "file_size": row["file_size"],
        "file_hash": row["file_hash"],
        "candidate_name": row["candidate_name"],
        "email": row["email"],
        "phone": row["phone"],
        "links": json.loads(row["links"] or "[]"),
        "skills": json.loads(row["skills"] or "[]"),
        "word_count": row["word_count"],
        "uploaded_at": row["uploaded_at"],
    }
    if include_text:
        data["raw_text"] = row["raw_text"]
        data["normalized_text"] = row["normalized_text"]
    return data


def row_to_pair_dict(row: Any) -> dict[str, Any]:
    """Convert a joined similarity_pairs row into an API-ready dictionary."""
    return {
        "id": row["id"],
        "cv_a_id": row["cv_a_id"],
        "cv_b_id": row["cv_b_id"],
        "cv_a_filename": row["cv_a_filename"],
        "cv_b_filename": row["cv_b_filename"],
        "cv_a_candidate": row["cv_a_candidate"],
        "cv_b_candidate": row["cv_b_candidate"],
        "cv_a_email": row["cv_a_email"],
        "cv_b_email": row["cv_b_email"],
        "similarity_score": row["similarity_score"],
        "risk_level": row["risk_level"],
        "is_flagged": bool(row["is_flagged"]),
        "match_reasons": json.loads(row["match_reasons"] or "[]"),
        "review_status": row["review_status"],
        "reviewer_notes": row["reviewer_notes"] or "",
        "analyzed_at": row["analyzed_at"],
    }


def recalculate_all_similarities(
    review_threshold: float = DEFAULT_REVIEW_THRESHOLD,
    high_risk_threshold: float = DEFAULT_HIGH_RISK_THRESHOLD,
    db_path: Path = DB_PATH,
) -> list[dict[str, Any]]:
    """Recompute pairwise similarities across all CVs while preserving HR review decisions."""
    with get_connection(db_path) as conn:
        cv_rows = conn.execute("SELECT * FROM cvs ORDER BY id ASC").fetchall()
        cvs = [row_to_cv_dict(r, include_text=True) for r in cv_rows]

        existing_reviews: dict[tuple[int, int], tuple[str, str]] = {}
        for row in conn.execute(
            "SELECT cv_a_id, cv_b_id, review_status, reviewer_notes FROM similarity_pairs"
        ).fetchall():
            existing_reviews[(row["cv_a_id"], row["cv_b_id"])] = (
                row["review_status"],
                row["reviewer_notes"] or "",
            )

        conn.execute("DELETE FROM similarity_pairs")
        pairs = compute_pairwise_similarities(
            cvs,
            review_threshold=review_threshold,
            high_risk_threshold=high_risk_threshold,
        )

        for pair in pairs:
            key = (pair["cv_a_id"], pair["cv_b_id"])
            review_status, reviewer_notes = existing_reviews.get(key, ("pending", ""))
            conn.execute(
                """
                INSERT INTO similarity_pairs (
                    cv_a_id, cv_b_id, similarity_score, risk_level,
                    is_flagged, match_reasons, review_status, reviewer_notes, analyzed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pair["cv_a_id"],
                    pair["cv_b_id"],
                    pair["similarity_score"],
                    pair["risk_level"],
                    1 if pair["is_flagged"] else 0,
                    json.dumps(pair["match_reasons"]),
                    review_status,
                    reviewer_notes,
                    pair["analyzed_at"],
                ),
            )

    return fetch_pairs(db_path=db_path)


def fetch_pairs(
    flagged_only: bool = False,
    min_score: float = 0.0,
    db_path: Path = DB_PATH,
) -> list[dict[str, Any]]:
    """Fetch similarity pairs joined with CV metadata."""
    query = """
        SELECT
            sp.*,
            a.filename AS cv_a_filename,
            a.candidate_name AS cv_a_candidate,
            a.email AS cv_a_email,
            b.filename AS cv_b_filename,
            b.candidate_name AS cv_b_candidate,
            b.email AS cv_b_email
        FROM similarity_pairs sp
        JOIN cvs a ON sp.cv_a_id = a.id
        JOIN cvs b ON sp.cv_b_id = b.id
        WHERE sp.similarity_score >= ?
    """
    params: list[Any] = [min_score]
    if flagged_only:
        query += " AND sp.is_flagged = 1"
    query += " ORDER BY sp.similarity_score DESC, sp.id ASC"

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [row_to_pair_dict(r) for r in rows]


def get_analysis_summary(db_path: Path = DB_PATH) -> dict[str, int]:
    """Return aggregate counts for the dashboard."""
    with get_connection(db_path) as conn:
        total_cvs = conn.execute("SELECT COUNT(*) FROM cvs").fetchone()[0]
        total_pairs = conn.execute("SELECT COUNT(*) FROM similarity_pairs").fetchone()[0]
        flagged_pairs = conn.execute(
            "SELECT COUNT(*) FROM similarity_pairs WHERE is_flagged = 1"
        ).fetchone()[0]
        high_risk_pairs = conn.execute(
            "SELECT COUNT(*) FROM similarity_pairs WHERE risk_level = 'high'"
        ).fetchone()[0]
        confirmed_duplicates = conn.execute(
            "SELECT COUNT(*) FROM similarity_pairs WHERE review_status = 'confirmed_duplicate'"
        ).fetchone()[0]
        pending_reviews = conn.execute(
            "SELECT COUNT(*) FROM similarity_pairs WHERE is_flagged = 1 AND review_status = 'pending'"
        ).fetchone()[0]

    return {
        "total_cvs": total_cvs,
        "total_pairs": total_pairs,
        "flagged_pairs": flagged_pairs,
        "high_risk_pairs": high_risk_pairs,
        "confirmed_duplicates": confirmed_duplicates,
        "pending_reviews": pending_reviews,
    }
