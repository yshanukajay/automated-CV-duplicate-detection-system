import React, { useEffect, useState } from "react";
import { X } from "lucide-react";
import { getCVDetail } from "../api/client";
import type { CVDetail, ReviewStatus, SimilarityPair } from "../types";

interface ComparisonModalProps {
  pair: SimilarityPair | null;
  onClose: () => void;
  onSaveReview: (pairId: number, status: ReviewStatus, notes: string) => Promise<void>;
}

export const ComparisonModal: React.FC<ComparisonModalProps> = ({
  pair,
  onClose,
  onSaveReview,
}) => {
  const [cvA, setCvA] = useState<CVDetail | null>(null);
  const [cvB, setCvB] = useState<CVDetail | null>(null);
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!pair) return;
    setNotes(pair.reviewer_notes || "");
    Promise.all([getCVDetail(pair.cv_a_id), getCVDetail(pair.cv_b_id)])
      .then(([a, b]) => {
        setCvA(a);
        setCvB(b);
      })
      .catch(() => {
        setCvA(null);
        setCvB(null);
      });
  }, [pair]);

  if (!pair) return null;

  const handleStatus = async (status: ReviewStatus) => {
    setSaving(true);
    try {
      await onSaveReview(pair.id, status, notes);
      onClose();
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h2 style={{ margin: 0 }}>
              Side-by-Side Comparison ({pair.similarity_score.toFixed(1)}% Similar)
            </h2>
            <small style={{ color: "#64748b" }}>
              {pair.match_reasons.join(" · ") || "TF-IDF Cosine Similarity"}
            </small>
          </div>
          <button className="btn btn-sm" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <div className="compare-grid">
          <div>
            <h4 style={{ margin: "0 0 4px" }}>{cvA?.candidate_name || pair.cv_a_filename}</h4>
            <div style={{ fontSize: "12.5px", color: "#64748b", marginBottom: "8px" }}>
              {cvA?.filename} · {cvA?.email || "No email"} · {cvA?.phone || "No phone"}
            </div>
            <div className="cv-text-box">{cvA?.raw_text || "Loading..."}</div>
          </div>
          <div>
            <h4 style={{ margin: "0 0 4px" }}>{cvB?.candidate_name || pair.cv_b_filename}</h4>
            <div style={{ fontSize: "12.5px", color: "#64748b", marginBottom: "8px" }}>
              {cvB?.filename} · {cvB?.email || "No email"} · {cvB?.phone || "No phone"}
            </div>
            <div className="cv-text-box">{cvB?.raw_text || "Loading..."}</div>
          </div>
        </div>

        <div style={{ marginTop: "12px" }}>
          <label style={{ display: "block", fontSize: "13px", fontWeight: 600, marginBottom: "6px" }}>
            HR Reviewer Notes
          </label>
          <textarea
            rows={2}
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Optional notes for recruitment team..."
            style={{
              width: "100%",
              padding: "8px 10px",
              borderRadius: "8px",
              border: "1px solid #cbd5e1",
              fontFamily: "inherit",
            }}
          />
        </div>

        <div style={{ display: "flex", gap: "10px", justifyContent: "flex-end", marginTop: "16px" }}>
          <button
            className="btn"
            disabled={saving}
            onClick={() => void handleStatus("not_duplicate")}
          >
            Mark Not Duplicate
          </button>
          <button
            className="btn btn-primary"
            disabled={saving}
            onClick={() => void handleStatus("confirmed_duplicate")}
          >
            Confirm Duplicate
          </button>
        </div>
      </div>
    </div>
  );
};
