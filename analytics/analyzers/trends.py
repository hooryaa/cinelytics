from __future__ import annotations

from typing import List

import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity


class TrendAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT EXTRACT(YEAR FROM f.release_date) as release_year, f.worldwide_revenue as revenue FROM mart.fact_box_office f WHERE f.release_date IS NOT NULL")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        insights: List[Insight] = []

        grp = df.groupby("release_year").revenue.agg(["sum", "count"]).reset_index()
        recent = grp[grp.release_year >= (grp.release_year.max() - 10)]
        if recent.empty:
            return []
        # simple trend: compare last 5 years avg vs previous 5 years
        years = sorted(recent.release_year.unique())
        if len(years) < 6:
            return []
        last5 = recent[recent.release_year >= years[-5]].sum()["sum"]
        prev5 = recent[recent.release_year < years[-5]].sum()["sum"]
        if prev5 <= 0:
            return []
        pct_change = (last5 - prev5) / prev5
        severity = Severity.INFO if pct_change >= 0 else Severity.WARNING
        insights.append(
            Insight(
                title="Revenue trend (decade comparison)",
                category="Trend",
                severity=severity,
                description=f"Revenue change over recent decade: {pct_change:.2%}.",
                why_it_matters="Shifts in total revenue reflect market demand and distribution effectiveness.",
                confidence_score=0.85,
                supporting_metrics={"recent_5_years_revenue": int(last5), "previous_5_years_revenue": int(prev5), "pct_change": round(pct_change, 3)},
            )
        )
        return insights
