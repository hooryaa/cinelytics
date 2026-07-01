from __future__ import annotations

from typing import List

from analytics.models.executive_report import ExecutiveReport


class MarkdownFormatter:
    def format_insight(self, insight) -> str:
        parts = [
            f"### {insight.title}",
            f"**Category:** {insight.category}  ",
            f"**Severity:** {insight.severity}  ",
            f"**Confidence:** {round(insight.confidence_score*100,1)}%  ",
            "",
            insight.description,
            "",
            "**Why it matters:**",
            insight.why_it_matters,
            "",
            "**Supporting metrics:**",
        ]
        for k, v in (insight.supporting_metrics or {}).items():
            parts.append(f"- {k}: {v}")
        if insight.sql_reference:
            parts.append("")
            parts.append("**SQL:**")
            parts.append(f"```")
            parts.append(insight.sql_reference)
            parts.append(f"```")
        return "\n".join(parts)

    def format(self, report: ExecutiveReport) -> str:
        lines: List[str] = []
        lines.append("# Executive Brief")
        lines.append("")
        lines.append(f"Generated: {report.generated_at.isoformat()}")
        lines.append("")
        lines.append(f"Total insights: {len(report.insights)}")
        lines.append("\n---\n")
        for insight in report.insights:
            lines.append(self.format_insight(insight))
            lines.append("\n---\n")
        return "\n".join(lines)
