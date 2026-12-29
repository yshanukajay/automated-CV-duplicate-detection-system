export type ReviewStatus = "pending" | "confirmed_duplicate" | "not_duplicate";
export type RiskLevel = "high" | "medium" | "low";

export interface CVSummary {
  id: number;
  filename: string;
  file_type: string;
  file_size: number;
  file_hash: string;
  candidate_name: string | null;
  email: string | null;
  phone: string | null;
  links: string[];
  skills: string[];
  word_count: number;
  uploaded_at: string;
}

export interface CVDetail extends CVSummary {
  raw_text: string;
}

export interface UploadResultItem {
  filename: string;
  status: "uploaded" | "error";
  cv: CVSummary | null;
  error: string | null;
}

export interface UploadResponse {
  uploaded_count: number;
  error_count: number;
  results: UploadResultItem[];
}

export interface SimilarityPair {
  id: number;
  cv_a_id: number;
  cv_b_id: number;
  cv_a_filename: string;
  cv_b_filename: string;
  cv_a_candidate: string | null;
  cv_b_candidate: string | null;
  cv_a_email: string | null;
  cv_b_email: string | null;
  similarity_score: number;
  risk_level: RiskLevel;
  is_flagged: boolean;
  match_reasons: string[];
  review_status: ReviewStatus;
  reviewer_notes: string;
  analyzed_at: string;
}

export interface AnalysisSummary {
  total_cvs: number;
  total_pairs: number;
  flagged_pairs: number;
  high_risk_pairs: number;
  confirmed_duplicates: number;
  pending_reviews: number;
}
