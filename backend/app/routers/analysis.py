"""API router for similarity analysis and HR duplicate review."""

from fastapi import APIRouter, HTTPException, Query

from app.database import get_connection
from app.models import (
    AnalysisRunRequest,
    AnalysisSummary,
    ReviewUpdateRequest,
    SimilarityPairOut,
)
from app.services.store import (
    fetch_pairs,
    get_analysis_summary,
    recalculate_all_similarities,
    row_to_pair_dict,
)

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])


@router.post("/run", response_model=list[SimilarityPairOut])
def run_analysis(payload: AnalysisRunRequest):
    """Re-run TF-IDF and Cosine Similarity analysis with custom thresholds."""
    if payload.high_risk_threshold < payload.review_threshold:
        raise HTTPException(
            status_code=400,
            detail="high_risk_threshold must be greater than or equal to review_threshold.",
        )
    pairs = recalculate_all_similarities(
        review_threshold=payload.review_threshold,
        high_risk_threshold=payload.high_risk_threshold,
    )
    return [SimilarityPairOut(**p) for p in pairs]


@router.get("/summary", response_model=AnalysisSummary)
def analysis_summary():
    """Get dashboard KPI summary counts."""
    return AnalysisSummary(**get_analysis_summary())


@router.get("/pairs", response_model=list[SimilarityPairOut])
def list_pairs(
    flagged_only: bool = Query(default=False),
    min_score: float = Query(default=0.0, ge=0.0, le=100.0),
):
    """List pairwise CV similarity results."""
    pairs = fetch_pairs(flagged_only=flagged_only, min_score=min_score)
    return [SimilarityPairOut(**p) for p in pairs]


@router.patch("/pairs/{pair_id}/review", response_model=SimilarityPairOut)
def update_pair_review(pair_id: int, payload: ReviewUpdateRequest):
    """Update HR review status and reviewer notes for a similarity pair."""
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM similarity_pairs WHERE id = ?", (pair_id,)
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Similarity pair not found")

        conn.execute(
            """
            UPDATE similarity_pairs
            SET review_status = ?, reviewer_notes = ?
            WHERE id = ?
            """,
            (payload.review_status, payload.reviewer_notes, pair_id),
        )
        row = conn.execute(
            """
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
            WHERE sp.id = ?
            """,
            (pair_id,),
        ).fetchone()

    return SimilarityPairOut(**row_to_pair_dict(row))
