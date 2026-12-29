import React from "react";
import { Trash2 } from "lucide-react";
import type { CVSummary } from "../types";

interface CandidateTableProps {
  cvs: CVSummary[];
  onDelete: (id: number) => Promise<void>;
}

export const CandidateTable: React.FC<CandidateTableProps> = ({ cvs, onDelete }) => {
  if (cvs.length === 0) {
    return (
      <div className="card" style={{ textAlign: "center", color: "#64748b" }}>
        No CVs uploaded yet. Upload two or more PDF/DOCX CVs above to detect duplicates.
      </div>
    );
  }

  return (
    <div className="card" style={{ overflowX: "auto" }}>
      <table>
        <thead>
          <tr>
            <th>Candidate</th>
            <th>File</th>
            <th>Contact</th>
            <th>Extracted Skills</th>
            <th>Words</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {cvs.map((cv) => (
            <tr key={cv.id}>
              <td>
                <strong>{cv.candidate_name || "Unknown Candidate"}</strong>
              </td>
              <td>
                <div>{cv.filename}</div>
                <small style={{ color: "#64748b" }}>
                  {cv.file_type.toUpperCase()} · {(cv.file_size / 1024).toFixed(1)} KB
                </small>
              </td>
              <td>
                <div>{cv.email || <span style={{ color: "#94a3b8" }}>No email</span>}</div>
                <small style={{ color: "#64748b" }}>{cv.phone || "No phone"}</small>
              </td>
              <td>
                {cv.skills.length > 0 ? (
                  cv.skills.slice(0, 6).map((skill) => (
                    <span className="skill-chip" key={skill}>
                      {skill}
                    </span>
                  ))
                ) : (
                  <span style={{ color: "#94a3b8" }}>—</span>
                )}
                {cv.skills.length > 6 && (
                  <small style={{ color: "#64748b" }}>+{cv.skills.length - 6} more</small>
                )}
              </td>
              <td>{cv.word_count}</td>
              <td>
                <button
                  className="btn btn-sm btn-danger"
                  onClick={() => void onDelete(cv.id)}
                  title="Delete CV"
                >
                  <Trash2 size={14} /> Remove
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
