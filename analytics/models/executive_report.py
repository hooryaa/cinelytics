from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List

from .insight import Insight


@dataclass
class ExecutiveReport:
    generated_at: datetime
    insights: List[Insight]

    def summary(self) -> dict:
        return {
            "generated_at": self.generated_at.isoformat(),
            "insights_count": len(self.insights),
        }
