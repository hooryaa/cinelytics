from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity
from analytics.utils.statistics import pearson_correlation, spearman_correlation, confidence_from_sample_size


class CorrelationAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT f.worldwide_revenue AS revenue, f.production_budget AS budget, f.vote_average, m.runtime FROM mart.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id = m.tmdb_id")
        if not rows:
            return []
        df = pd.DataFrame(rows).dropna(subset=["revenue", "budget"])
        insights: List[Insight] = []

        if len(df) < 10:
            return []

        # Budget vs Revenue
        pearson = pearson_correlation(df["budget"], df["revenue"])
        spearman = spearman_correlation(df["budget"], df["revenue"])
        if abs(pearson) >= 0.5:
            conf = confidence_from_sample_size(len(df), pearson)
            insights.append(
                Insight(
                    title="Budget vs Revenue correlation",
                    category="Correlation",
                    severity=Severity.INFO,
                    description=f"Budget and revenue show a correlation (pearson={pearson:.2f}, spearman={spearman:.2f}).",
                    why_it_matters="Understanding the relationship helps optimize budget allocation for expected returns.",
                    confidence_score=conf,
                    supporting_metrics={"pearson": round(pearson, 3), "spearman": round(spearman, 3), "n": len(df)},
                )
            )

        return insights
