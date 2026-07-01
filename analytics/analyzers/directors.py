from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity


class DirectorsAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT d.director, f.worldwide_revenue as revenue, d.tmdb_id FROM mart.dim_director d LEFT JOIN mart.fact_box_office f ON f.tmdb_id = d.tmdb_id")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        insights: List[Insight] = []

        ddf = df[df.director.notnull() & df.revenue.notnull()]
        if ddf.empty:
            return []

        grp = ddf.groupby("director").revenue.agg(["mean", "count"]).reset_index()
        grp = grp[grp["count"] >= 5]
        if grp.empty:
            return []
        top = grp.sort_values("mean", ascending=False).iloc[0]
        insights.append(
            Insight(
                title=f"Top director by average revenue: {top['director']}",
                category="Executive Fact",
                severity=Severity.INFO,
                description=f"Director {top['director']} has avg revenue ${int(top['mean']):,} across {int(top['count'])} films.",
                why_it_matters="Consider director track record when budgeting high-cost projects.",
                confidence_score=0.9,
                supporting_metrics={"director": top["director"], "average_revenue": int(top["mean"]), "film_count": int(top["count"])},
            )
        )
        return insights
