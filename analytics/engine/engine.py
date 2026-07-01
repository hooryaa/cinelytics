from __future__ import annotations

from typing import List

from analytics.models.insight import Insight


class Engine:
    """Orchestrates analyzers to produce Insights."""

    def __init__(self, analyzers: List[object]):
        self.analyzers = analyzers

    def run(self, repository) -> List[Insight]:
        insights: List[Insight] = []
        for analyzer in self.analyzers:
            try:
                result = analyzer.analyze(repository)
                if result:
                    insights.extend(result)
            except Exception as exc:  # keep analyzer failures isolated
                # create an insight describing the failure
                insights.append(
                    Insight(
                        title=f"Analyzer {analyzer.__class__.__name__} failed",
                        category="system",
                        severity="WARNING",
                        description=str(exc),
                        why_it_matters="Analyzer failure may hide insights.",
                        confidence_score=0.0,
                    )
                )
        return insights
