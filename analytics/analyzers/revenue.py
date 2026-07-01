from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity
from analytics.utils.statistics import confidence_from_sample_size


class RevenueAnalyzer(BaseAnalyzer):
    """Detect revenue-related executive insights."""

    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT f.tmdb_id, m.title, f.worldwide_revenue AS revenue, f.production_budget AS budget, g.genre AS genres, s.studio_name AS production_companies, d.director, EXTRACT(YEAR FROM f.release_date) AS release_year FROM mart.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id = m.tmdb_id LEFT JOIN mart.fact_movie_genre g on f.tmdb_id = g.tmdb_id LEFT JOIN mart.dim_studio s on f.tmdb_id = s.tmdb_id LEFT JOIN mart.dim_director d on f.tmdb_id = d.tmdb_id")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        df = df[df.revenue.notnull()]
        insights: List[Insight] = []

        # Highest grossing genre
        if "genres" in df.columns:
            # genres could be list-like or string; normalize
            exploded = df.explode("genres") if df.genres.apply(lambda x: isinstance(x, list)).any() else df.assign(genres=df.genres)
            exploded = exploded[exploded.genres.notnull()]
            if not exploded.empty:
                grp = exploded.groupby("genres").revenue.agg(["sum", "count", "mean"]).reset_index()
                top = grp.sort_values("sum", ascending=False).iloc[0]
                confidence = confidence_from_sample_size(int(top["count"]), float(top["mean"]) / (df.revenue.mean() + 1e-9))
                insights.append(
                    Insight(
                        title=f"Highest grossing genre: {top['genres']}",
                        category="Revenue",
                        severity=Severity.SUCCESS,
                        description=f"{top['genres']} generated ${int(top['sum']):,} total box office across {int(top['count'])} films.",
                        why_it_matters=f"This genre accounts for the largest share of total revenue; consider allocating distribution resources accordingly.",
                        metric="total_revenue",
                        metric_unit="USD",
                        confidence_score=confidence,
                        supporting_metrics={
                            "genre": top["genres"],
                            "total_revenue": int(top["sum"]),
                            "film_count": int(top["count"]),
                        },
                    )
                )

        # Highest grossing director (with min films)
        if "director" in df.columns:
            ddf = df[df.director.notnull()]
            if not ddf.empty:
                grp = ddf.groupby("director").revenue.agg(["mean", "count"]).reset_index()
                grp = grp[grp["count"] >= 3]
                if not grp.empty:
                    top = grp.sort_values("mean", ascending=False).iloc[0]
                    confidence = confidence_from_sample_size(int(top["count"]), float(top["mean"]) / (df.revenue.mean() + 1e-9))
                    insights.append(
                        Insight(
                            title=f"Top director by average box office: {top['director']}",
                            category="Revenue",
                            severity=Severity.INFO,
                            description=f"Director {top['director']} has average revenue ${int(top['mean']):,} across {int(top['count'])} films.",
                            why_it_matters="Directors with consistent high box office may be strategic partners for high-return projects.",
                            metric="average_revenue",
                            metric_unit="USD",
                            confidence_score=confidence,
                            supporting_metrics={
                                "director": top["director"],
                                "average_revenue": int(top["mean"]),
                                "film_count": int(top["count"]),
                            },
                        )
                    )

        return insights
