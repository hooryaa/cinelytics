from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from typing import List

from analytics.engine.engine import Engine
from analytics.formatters.json_formatter import JSONFormatter
from analytics.formatters.markdown_formatter import MarkdownFormatter
from analytics.models.executive_report import ExecutiveReport

logger = logging.getLogger(__name__)


class InsightService:
    def __init__(self, engine: Engine, reports_dir: str | None = None):
        self.engine = engine
        self.reports_dir = reports_dir or os.path.join(os.getcwd(), "reports")
        os.makedirs(self.reports_dir, exist_ok=True)

    def run(self, repository) -> ExecutiveReport:
        insights = self.engine.run(repository)
        report = ExecutiveReport(generated_at=datetime.utcnow(), insights=insights)
        self._write_reports(report)
        logger.info("Generated executive report with %d insights", len(insights))
        return report

    def _write_reports(self, report: ExecutiveReport) -> None:
        md = MarkdownFormatter().format(report)
        json_text = JSONFormatter().format(report)
        md_path = os.path.join(self.reports_dir, "executive_brief.md")
        json_path = os.path.join(self.reports_dir, "executive_brief.json")
        html_path = os.path.join(self.reports_dir, "executive_brief.html")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md)
        with open(json_path, "w", encoding="utf-8") as f:
            f.write(json_text)
        # simple HTML wrapper
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(f"<html><body><pre>{md}</pre></body></html>")
