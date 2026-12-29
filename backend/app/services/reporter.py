"""Report generation service for CSV, JSON, and printable HTML reports."""

import csv
import html
import io
import json
from datetime import datetime, timezone
from typing import Any


def generate_csv_report(pairs: list[dict[str, Any]]) -> str:
    """Generate a CSV report of CV similarity pairs."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Pair ID",
            "CV A Filename",
            "CV A Candidate",
            "CV A Email",
            "CV B Filename",
            "CV B Candidate",
            "CV B Email",
            "Similarity (%)",
            "Risk Level",
            "Flagged",
            "HR Review Status",
            "Match Reasons",
            "Reviewer Notes",
            "Analyzed At",
        ]
    )
    for p in pairs:
        writer.writerow(
            [
                p["id"],
                p["cv_a_filename"],
                p.get("cv_a_candidate") or "",
                p.get("cv_a_email") or "",
                p["cv_b_filename"],
                p.get("cv_b_candidate") or "",
                p.get("cv_b_email") or "",
                f"{p['similarity_score']:.2f}",
                p["risk_level"].upper(),
                "Yes" if p["is_flagged"] else "No",
                p["review_status"],
                "; ".join(p.get("match_reasons") or []),
                p.get("reviewer_notes") or "",
                p["analyzed_at"],
            ]
        )
    return output.getvalue()


def generate_json_report(summary: dict[str, int], pairs: list[dict[str, Any]]) -> str:
    """Generate a structured JSON report."""
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "pairs": pairs,
    }
    return json.dumps(payload, indent=2)


def generate_html_report(summary: dict[str, int], pairs: list[dict[str, Any]]) -> str:
    """Generate a clean, printable HTML duplicate detection report."""
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    rows_html = []
    for p in pairs:
        reasons = ", ".join(p.get("match_reasons") or []) or "—"
        badge_class = f"badge-{p['risk_level']}"
        rows_html.append(
            f"""
            <tr>
                <td>{html.escape(p['cv_a_filename'])}<br><small>{html.escape(p.get('cv_a_candidate') or 'Unknown')}</small></td>
                <td>{html.escape(p['cv_b_filename'])}<br><small>{html.escape(p.get('cv_b_candidate') or 'Unknown')}</small></td>
                <td><strong>{p['similarity_score']:.1f}%</strong></td>
                <td><span class="badge {badge_class}">{p['risk_level'].upper()}</span></td>
                <td>{html.escape(p['review_status'].replace('_', ' ').title())}</td>
                <td>{html.escape(reasons)}</td>
            </tr>
            """
        )

    table_body = "\n".join(rows_html) if rows_html else (
        '<tr><td colspan="6" style="text-align:center;">No similarity pairs recorded.</td></tr>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>CV Duplicate Detection Report</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 32px; color: #1e293b; }}
  h1 {{ margin-bottom: 4px; }}
  .meta {{ color: #64748b; margin-bottom: 24px; }}
  .stats {{ display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }}
  .stat {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 18px; min-width: 140px; }}
  .stat-value {{ font-size: 22px; font-weight: 700; color: #0f172a; }}
  .stat-label {{ font-size: 12px; color: #64748b; text-transform: uppercase; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ border: 1px solid #e2e8f0; padding: 10px 12px; text-align: left; vertical-align: top; }}
  th {{ background: #f1f5f9; font-weight: 600; }}
  .badge {{ padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; }}
  .badge-high {{ background: #fee2e2; color: #991b1b; }}
  .badge-medium {{ background: #fef3c7; color: #92400e; }}
  .badge-low {{ background: #dcfce7; color: #166534; }}
</style>
</head>
<body>
  <h1>Automated CV Duplicate Detection Report</h1>
  <div class="meta">Generated on {generated_at}</div>
  <div class="stats">
    <div class="stat"><div class="stat-value">{summary['total_cvs']}</div><div class="stat-label">Total CVs</div></div>
    <div class="stat"><div class="stat-value">{summary['total_pairs']}</div><div class="stat-label">Pairs Compared</div></div>
    <div class="stat"><div class="stat-value">{summary['flagged_pairs']}</div><div class="stat-label">Flagged Pairs</div></div>
    <div class="stat"><div class="stat-value">{summary['high_risk_pairs']}</div><div class="stat-label">High Risk</div></div>
    <div class="stat"><div class="stat-value">{summary['confirmed_duplicates']}</div><div class="stat-label">Confirmed Duplicates</div></div>
  </div>
  <table>
    <thead>
      <tr>
        <th>CV A</th>
        <th>CV B</th>
        <th>Similarity</th>
        <th>Risk</th>
        <th>HR Status</th>
        <th>Match Signals</th>
      </tr>
    </thead>
    <tbody>
      {table_body}
    </tbody>
  </table>
</body>
</html>"""
