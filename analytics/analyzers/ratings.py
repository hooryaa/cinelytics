from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity


class RatingsAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT m.title, f.vote_average, g.genre as genres FROM mart.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id = m.tmdb_id LEFT JOIN mart.fact_movie_genre g ON f.tmdb_id = g.tmdb_id")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        insights: List[Insight] = []

        if df.vote_average.notnull().sum() < 10:
            return []

        # highest rated genre
        if "genres" in df.columns:
            exploded = df.explode("genres") if df.genres.apply(lambda x: isinstance(x, list)).any() else df.assign(genres=df.genres)
            exploded = exploded[exploded.genres.notnull() & exploded.vote_average.notnull()]
            grp = exploded.groupby("genres").vote_average.agg(["mean", "count"]).reset_index()
            grp = grp[grp["count"] >= 5]
            if not grp.empty:
                top = grp.sort_values("mean", ascending=False).iloc[0]
                insights.append(
                    Insight(
                        title=f"Highest rated genre: {top['genres']}",
                        category="Ratings",
                        severity=Severity.INFO,
                        description=f"{top['genres']} has average rating {top['mean']:.2f} across {int(top['count'])} films.",
                        why_it_matters="High-rated genres may influence development and critical positioning.",
                        confidence_score=0.8,
                        supporting_metrics={"genre": top["genres"], "average_rating": round(float(top["mean"]), 2), "film_count": int(top["count"])},
                    )
                )

        return insights
