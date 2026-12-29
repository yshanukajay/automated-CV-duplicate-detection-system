"""API router for downloading duplicate detection reports."""

from typing import Literal
from fastapi import APIRouter, Query
from fastapi.responses import Response

from app.services.reporter import (
    generate_csv_report,
    generate_html_report,
    generate_json_report,
)
from app.services.store import fetch_pairs, get_analysis_summary

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/download")
def download_report(
    format: Literal["csv", "json", "html"] = Query(default="csv"),
    flagged_only: bool = Query(default=False),
):
    """Download a duplicate detection report in CSV, JSON, or HTML format."""
    pairs = fetch_pairs(flagged_only=flagged_only)
    summary = get_analysis_summary()

    if format == "csv":
        content = generate_csv_report(pairs)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="cv_duplicate_report.csv"'},
        )
    if format == "json":
        content = generate_json_report(summary, pairs)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": 'attachment; filename="cv_duplicate_report.json"'},
        )

    content = generate_html_report(summary, pairs)
    return Response(
        content=content,
        media_type="text/html",
        headers={"Content-Disposition": 'attachment; filename="cv_duplicate_report.html"'},
    )
