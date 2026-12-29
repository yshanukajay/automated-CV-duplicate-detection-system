import { useCallback, useEffect, useState } from "react";
import {
  deleteCV,
  getSummary,
  listCVs,
  listPairs,
  runAnalysis,
  updatePairReview,
  uploadCVs,
} from "./api/client";
import { CandidateTable } from "./components/CandidateTable";
import { ComparisonModal } from "./components/ComparisonModal";
import { DashboardStats } from "./components/DashboardStats";
import { ReportExport } from "./components/ReportExport";
import { SimilarityTable } from "./components/SimilarityTable";
import { UploadZone } from "./components/UploadZone";
import type { AnalysisSummary, CVSummary, ReviewStatus, SimilarityPair } from "./types";

const EMPTY_SUMMARY: AnalysisSummary = {
  total_cvs: 0,
  total_pairs: 0,
  flagged_pairs: 0,
  high_risk_pairs: 0,
  confirmed_duplicates: 0,
  pending_reviews: 0,
};

export function App() {
  const [cvs, setCvs] = useState<CVSummary[]>([]);
  const [pairs, setPairs] = useState<SimilarityPair[]>([]);
  const [summary, setSummary] = useState<AnalysisSummary>(EMPTY_SUMMARY);
  const [activeTab, setActiveTab] = useState<"pairs" | "cvs">("pairs");
  const [flaggedOnly, setFlaggedOnly] = useState(false);
  const [reviewThreshold, setReviewThreshold] = useState(65);
  const [highRiskThreshold, setHighRiskThreshold] = useState(85);
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [selectedPair, setSelectedPair] = useState<SimilarityPair | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const refreshAll = useCallback(async () => {
    const [cvList, pairList, sum] = await Promise.all([
      listCVs(),
      listPairs(flaggedOnly, 0),
      getSummary(),
    ]);
    setCvs(cvList);
    setPairs(pairList);
    setSummary(sum);
  }, [flaggedOnly]);

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  const handleUpload = async (files: File[]) => {
    setIsUploading(true);
    setNotice(null);
    try {
      const res = await uploadCVs(files);
      const errors = res.results.filter((r) => r.status === "error").map((r) => `${r.filename}: ${r.error}`);
      if (errors.length > 0) {
        setNotice(`Uploaded ${res.uploaded_count} CV(s). Errors: ${errors.join(" | ")}`);
      } else {
        setNotice(`Successfully uploaded and analyzed ${res.uploaded_count} CV(s).`);
      }
      await refreshAll();
    } catch (err) {
      setNotice(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (id: number) => {
    await deleteCV(id);
    await refreshAll();
  };

  const handleRecalculate = async () => {
    setIsAnalyzing(true);
    try {
      await runAnalysis(reviewThreshold, highRiskThreshold);
      await refreshAll();
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSaveReview = async (pairId: number, status: ReviewStatus, notes: string) => {
    await updatePairReview(pairId, status, notes);
    await refreshAll();
  };

  return (
    <div className="container">
      <div className="header">
        <div>
          <h1>Automated CV Duplicate Detection System</h1>
          <p>Upload candidate CVs, detect duplicates with TF-IDF &amp; Cosine Similarity, and export HR reports.</p>
        </div>
      </div>

      {notice && (
        <div
          className="card"
          style={{
            background: "#eef2ff",
            borderColor: "#c7d2fe",
            padding: "12px 16px",
            fontSize: "13.5px",
          }}
        >
          {notice}
        </div>
      )}

      <UploadZone onUpload={handleUpload} isUploading={isUploading} />
      <DashboardStats summary={summary} />

      <ReportExport
        reviewThreshold={reviewThreshold}
        highRiskThreshold={highRiskThreshold}
        flaggedOnly={flaggedOnly}
        onReviewThresholdChange={setReviewThreshold}
        onHighRiskThresholdChange={setHighRiskThreshold}
        onFlaggedOnlyChange={setFlaggedOnly}
        onRecalculate={handleRecalculate}
        isAnalyzing={isAnalyzing}
      />

      <div className="tabs">
        <button
          className={`tab ${activeTab === "pairs" ? "active" : ""}`}
          onClick={() => setActiveTab("pairs")}
        >
          Similarity Matches ({pairs.length})
        </button>
        <button
          className={`tab ${activeTab === "cvs" ? "active" : ""}`}
          onClick={() => setActiveTab("cvs")}
        >
          Uploaded CVs ({cvs.length})
        </button>
      </div>

      {activeTab === "pairs" ? (
        <SimilarityTable pairs={pairs} onInspect={setSelectedPair} />
      ) : (
        <CandidateTable cvs={cvs} onDelete={handleDelete} />
      )}

      <ComparisonModal
        pair={selectedPair}
        onClose={() => setSelectedPair(null)}
        onSaveReview={handleSaveReview}
      />
    </div>
  );
}

export default App;
