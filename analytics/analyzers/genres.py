from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity


class GenresAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT genre as genres FROM mart.fact_movie_genre")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        insights: List[Insight] = []

        if "genres" not in df.columns:
            return []

        exploded = df.explode("genres") if df.genres.apply(lambda x: isinstance(x, list)).any() else df.assign(genres=df.genres)
        exploded = exploded[exploded.genres.notnull()]
        counts = exploded.genres.value_counts().head(5)
        insights.append(
            Insight(
                title="Top genres by volume",
                category="Genres",
                severity=Severity.INFO,
                description=f"Top genres by film count: {', '.join(list(counts.index))}.",
                why_it_matters="Genre mix impacts catalogue strategy and content planning.",
                confidence_score=0.9,
                supporting_metrics={"top_genres": counts.to_dict()},
            )
        )
        return insights
