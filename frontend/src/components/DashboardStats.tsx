import React from "react";
import type { AnalysisSummary } from "../types";

interface DashboardStatsProps {
  summary: AnalysisSummary;
}

export const DashboardStats: React.FC<DashboardStatsProps> = ({ summary }) => {
  const items = [
    { label: "Total CVs", value: summary.total_cvs, color: "#0f172a" },
    { label: "Pairs Compared", value: summary.total_pairs, color: "#4f46e5" },
    { label: "Flagged Pairs", value: summary.flagged_pairs, color: "#d97706" },
    { label: "High Risk", value: summary.high_risk_pairs, color: "#dc2626" },
    { label: "Confirmed Duplicates", value: summary.confirmed_duplicates, color: "#dc2626" },
    { label: "Pending HR Review", value: summary.pending_reviews, color: "#0284c7" },
  ];

  return (
    <div className="stats-grid">
      {items.map((item) => (
        <div className="stat-card" key={item.label}>
          <div className="stat-label">{item.label}</div>
          <div className="stat-value" style={{ color: item.color }}>
            {item.value}
          </div>
        </div>
      ))}
    </div>
  );
};
