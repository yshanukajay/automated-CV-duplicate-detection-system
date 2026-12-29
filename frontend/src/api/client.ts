import type {
  AnalysisSummary,
  CVDetail,
  CVSummary,
  ReviewStatus,
  SimilarityPair,
  UploadResponse,
} from "../types";

const API_BASE = "/api";

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, options);
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || `Request failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function uploadCVs(files: File[]): Promise<UploadResponse> {
  const formData = new FormData();
  for (const file of files) {
    formData.append("files", file);
  }
  return request<UploadResponse>("/cvs/upload", {
    method: "POST",
    body: formData,
  });
}

export function listCVs(): Promise<CVSummary[]> {
  return request<CVSummary[]>("/cvs");
}

export function getCVDetail(cvId: number): Promise<CVDetail> {
  return request<CVDetail>(`/cvs/${cvId}`);
}

export function deleteCV(cvId: number): Promise<{ deleted: boolean; id: number }> {
  return request(`/cvs/${cvId}`, { method: "DELETE" });
}

export function getSummary(): Promise<AnalysisSummary> {
  return request<AnalysisSummary>("/analysis/summary");
}

export function listPairs(flaggedOnly = false, minScore = 0): Promise<SimilarityPair[]> {
  const params = new URLSearchParams({
    flagged_only: String(flaggedOnly),
    min_score: String(minScore),
  });
  return request<SimilarityPair[]>(`/analysis/pairs?${params.toString()}`);
}

export function runAnalysis(reviewThreshold: number, highRiskThreshold: number): Promise<SimilarityPair[]> {
  return request<SimilarityPair[]>("/analysis/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      review_threshold: reviewThreshold,
      high_risk_threshold: highRiskThreshold,
    }),
  });
}

export function updatePairReview(
  pairId: number,
  reviewStatus: ReviewStatus,
  reviewerNotes: string
): Promise<SimilarityPair> {
  return request<SimilarityPair>(`/analysis/pairs/${pairId}/review`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      review_status: reviewStatus,
      reviewer_notes: reviewerNotes,
    }),
  });
}

export function getReportDownloadUrl(format: "csv" | "json" | "html", flaggedOnly = false): string {
  return `${API_BASE}/reports/download?format=${format}&flagged_only=${flaggedOnly}`;
}
