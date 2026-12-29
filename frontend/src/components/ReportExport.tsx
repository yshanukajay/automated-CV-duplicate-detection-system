import React from "react";
import { Download, RefreshCw } from "lucide-react";
import { getReportDownloadUrl } from "../api/client";

interface ReportExportProps {
  reviewThreshold: number;
  highRiskThreshold: number;
  flaggedOnly: boolean;
  onReviewThresholdChange: (val: number) => void;
  onHighRiskThresholdChange: (val: number) => void;
  onFlaggedOnlyChange: (val: boolean) => void;
  onRecalculate: () => Promise<void>;
  isAnalyzing: boolean;
}

export const ReportExport: React.FC<ReportExportProps> = ({
  reviewThreshold,
  highRiskThreshold,
  flaggedOnly,
  onReviewThresholdChange,
  onHighRiskThresholdChange,
  onFlaggedOnlyChange,
  onRecalculate,
  isAnalyzing,
}) => {
  return (
    <div className="card">
      <div className="controls-row">
        <div style={{ display: "flex", flexWrap: "wrap", gap: "18px", alignItems: "center" }}>
          <label style={{ fontSize: "13px" }}>
            Review Threshold: <strong>{reviewThreshold}%</strong>
            <br />
            <input
              type="range"
              min={30}
              max={90}
              value={reviewThreshold}
              onChange={(e) => {
                const next = Number(e.target.value);
                onReviewThresholdChange(next);
                if (highRiskThreshold < next) {
                  onHighRiskThresholdChange(next);
                }
              }}
            />
          </label>

          <label style={{ fontSize: "13px" }}>
            High Risk Threshold: <strong>{highRiskThreshold}%</strong>
            <br />
            <input
              type="range"
              min={reviewThreshold}
              max={100}
              value={highRiskThreshold}
              onChange={(e) => onHighRiskThresholdChange(Number(e.target.value))}
            />
          </label>

          <label style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "13.5px" }}>
            <input
              type="checkbox"
              checked={flaggedOnly}
              onChange={(e) => onFlaggedOnlyChange(e.target.checked)}
            />
            Show Flagged Only
          </label>

          <button className="btn btn-primary" disabled={isAnalyzing} onClick={() => void onRecalculate()}>
            <RefreshCw size={14} /> {isAnalyzing ? "Analyzing..." : "Re-run Matching"}
          </button>
        </div>

        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <a className="btn" href={getReportDownloadUrl("csv", flaggedOnly)} download>
            <Download size={14} /> CSV Report
          </a>
          <a className="btn" href={getReportDownloadUrl("json", flaggedOnly)} download>
            <Download size={14} /> JSON Report
          </a>
          <a className="btn" href={getReportDownloadUrl("html", flaggedOnly)} download>
            <Download size={14} /> HTML Report
          </a>
        </div>
      </div>
    </div>
  );
};
