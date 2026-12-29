import React from "react";
import { Eye } from "lucide-react";
import type { SimilarityPair } from "../types";

interface SimilarityTableProps {
  pairs: SimilarityPair[];
  onInspect: (pair: SimilarityPair) => void;
}

const barColor = (risk: SimilarityPair["risk_level"]) => {
  if (risk === "high") return "#dc2626";
  if (risk === "medium") return "#d97706";
  return "#16a34a";
};

const statusLabel = (status: SimilarityPair["review_status"]) => {
  if (status === "confirmed_duplicate") return "Confirmed Duplicate";
  if (status === "not_duplicate") return "Not Duplicate";
  return "Pending Review";
};

export const SimilarityTable: React.FC<SimilarityTableProps> = ({ pairs, onInspect }) => {
  if (pairs.length === 0) {
    return (
      <div className="card" style={{ textAlign: "center", color: "#64748b" }}>
        No comparison pairs match the current filter. Upload at least 2 CVs to view similarity scores.
      </div>
    );
  }

  return (
    <div className="card" style={{ overflowX: "auto" }}>
      <table>
        <thead>
          <tr>
            <th>Candidate A</th>
            <th>Candidate B</th>
            <th>Similarity</th>
            <th>Risk</th>
            <th>Match Signals</th>
            <th>HR Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {pairs.map((pair) => (
            <tr key={pair.id}>
              <td>
                <strong>{pair.cv_a_candidate || "Unknown"}</strong>
                <div style={{ fontSize: "12px", color: "#64748b" }}>{pair.cv_a_filename}</div>
              </td>
              <td>
                <strong>{pair.cv_b_candidate || "Unknown"}</strong>
                <div style={{ fontSize: "12px", color: "#64748b" }}>{pair.cv_b_filename}</div>
              </td>
              <td>
                <strong>{pair.similarity_score.toFixed(1)}%</strong>
                <div className="score-bar-wrap">
                  <div
                    className="score-bar"
                    style={{
                      width: `${Math.min(pair.similarity_score, 100)}%`,
                      background: barColor(pair.risk_level),
                    }}
                  />
                </div>
              </td>
              <td>
                <span className={`badge badge-${pair.risk_level}`}>{pair.risk_level}</span>
              </td>
              <td style={{ maxWidth: "260px" }}>
                {pair.match_reasons.length > 0 ? (
                  <ul style={{ margin: 0, paddingLeft: "16px", fontSize: "12.5px" }}>
                    {pair.match_reasons.map((reason, idx) => (
                      <li key={idx}>{reason}</li>
                    ))}
                  </ul>
                ) : (
                  <span style={{ color: "#94a3b8", fontSize: "12.5px" }}>No duplicate signals</span>
                )}
              </td>
              <td>
                <span
                  className={`badge ${
                    pair.review_status === "confirmed_duplicate"
                      ? "badge-high"
                      : pair.review_status === "not_duplicate"
                      ? "badge-low"
                      : "badge-neutral"
                  }`}
                >
                  {statusLabel(pair.review_status)}
                </span>
              </td>
              <td>
                <button className="btn btn-sm" onClick={() => onInspect(pair)}>
                  <Eye size={14} /> Compare
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
