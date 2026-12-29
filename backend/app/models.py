"""Pydantic schemas for API requests and responses."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


ReviewStatus = Literal["pending", "confirmed_duplicate", "not_duplicate"]
RiskLevel = Literal["high", "medium", "low"]


class CVSummary(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    file_hash: str
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    links: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    word_count: int
    uploaded_at: str


class CVDetail(CVSummary):
    raw_text: str


class UploadResultItem(BaseModel):
    filename: str
    status: Literal["uploaded", "error"]
    cv: Optional[CVSummary] = None
    error: Optional[str] = None


class UploadResponse(BaseModel):
    uploaded_count: int
    error_count: int
    results: list[UploadResultItem]


class SimilarityPairOut(BaseModel):
    id: int
    cv_a_id: int
    cv_b_id: int
    cv_a_filename: str
    cv_b_filename: str
    cv_a_candidate: Optional[str] = None
    cv_b_candidate: Optional[str] = None
    cv_a_email: Optional[str] = None
    cv_b_email: Optional[str] = None
    similarity_score: float
    risk_level: RiskLevel
    is_flagged: bool
    match_reasons: list[str] = Field(default_factory=list)
    review_status: ReviewStatus
    reviewer_notes: str = ""
    analyzed_at: str


class AnalysisRunRequest(BaseModel):
    review_threshold: float = Field(default=65.0, ge=0.0, le=100.0)
    high_risk_threshold: float = Field(default=85.0, ge=0.0, le=100.0)


class AnalysisSummary(BaseModel):
    total_cvs: int
    total_pairs: int
    flagged_pairs: int
    high_risk_pairs: int
    confirmed_duplicates: int
    pending_reviews: int


class ReviewUpdateRequest(BaseModel):
    review_status: ReviewStatus
    reviewer_notes: str = ""
