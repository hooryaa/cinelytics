from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity


class DataQualityAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT f.tmdb_id, m.title, f.production_budget as budget, f.worldwide_revenue as revenue, f.vote_average FROM mart.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id = m.tmdb_id")
        if rows is None:
            return []
        df = pd.DataFrame(rows)
        insights: List[Insight] = []

        total = len(df)
        if total == 0:
            return []

        missing_budget = int(df.budget.isnull().sum())
        missing_revenue = int(df.revenue.isnull().sum())
        missing_rating = int(df.vote_average.isnull().sum())

        if missing_budget / total > 0.1:
            insights.append(
                Insight(
                    title="Missing budgets in dataset",
                    category="Data Quality",
                    severity=Severity.WARNING,
                    description=f"{missing_budget} of {total} movies are missing budget information.",
                    why_it_matters="Budget is required for ROI and financial analysis.",
                    confidence_score=0.9,
                    supporting_metrics={"missing_budget": missing_budget, "total_movies": total},
                )
            )

        if missing_rating / total > 0.2:
            insights.append(
                Insight(
                    title="Missing ratings",
                    category="Data Quality",
                    severity=Severity.INFO,
                    description=f"{missing_rating} of {total} movies missing vote_average.",
                    why_it_matters="Ratings are useful for quality and audience analysis.",
                    confidence_score=0.8,
                    supporting_metrics={"missing_ratings": missing_rating, "total_movies": total},
                )
            )

        return insights
