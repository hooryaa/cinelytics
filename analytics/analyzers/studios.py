from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity


class StudiosAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT s.studio_name as production_companies, f.worldwide_revenue as revenue, s.tmdb_id FROM mart.dim_studio s LEFT JOIN mart.fact_box_office f ON f.tmdb_id = s.tmdb_id")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        insights: List[Insight] = []

        if "production_companies" not in df.columns:
            return []

        exploded = df.explode("production_companies") if df.production_companies.apply(lambda x: isinstance(x, list)).any() else df.assign(production_companies=df.production_companies)
        exploded = exploded[exploded.production_companies.notnull() & exploded.revenue.notnull()]
        grp = exploded.groupby("production_companies").revenue.agg(["sum", "count"]).reset_index()
        if grp.empty:
            return []
        top = grp.sort_values("sum", ascending=False).iloc[0]
        insights.append(
            Insight(
                title=f"Top production company by revenue: {top['production_companies']}",
                category="Revenue",
                severity=Severity.INFO,
                description=f"{top['production_companies']} generated ${int(top['sum']):,} across {int(top['count'])} films.",
                why_it_matters="Top companies drive large portions of revenue; partnerships and licensing matter.",
                confidence_score=0.85,
                supporting_metrics={"company": top["production_companies"], "total_revenue": int(top["sum"]), "film_count": int(top["count"])},
            )
        )
        return insights
