from __future__ import annotations

import json
from typing import Any

from analytics.models.executive_report import ExecutiveReport


class JSONFormatter:
    def format(self, report: ExecutiveReport) -> str:
        payload = {
            "generated_at": report.generated_at.isoformat(),
            "insights": [insight.dict() for insight in report.insights],
        }
        return json.dumps(payload, indent=2, default=str)
