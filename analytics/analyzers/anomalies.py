from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd

from analytics.analyzers.base_analyzer import BaseAnalyzer
from analytics.models.insight import Insight, Severity
from analytics.utils.statistics import confidence_from_sample_size


class AnomalyAnalyzer(BaseAnalyzer):
    def analyze(self, repository) -> List[Insight]:
        rows = repository.fetch_all("SELECT f.tmdb_id, m.title, f.worldwide_revenue AS revenue, f.production_budget AS budget FROM mart.fact_box_office f LEFT JOIN mart.dim_movie m ON f.tmdb_id = m.tmdb_id")
        if not rows:
            return []
        df = pd.DataFrame(rows)
        df = df[df.revenue.notnull() & df.budget.notnull()]
        insights: List[Insight] = []

        if df.empty:
            return []

        df["roi"] = df["revenue"] / (df["budget"].replace(0, np.nan))
        df = df.replace([np.inf, -np.inf], np.nan).dropna(subset=["roi"])
        if df.empty:
            return []

        # top ROI
        top = df.sort_values("roi", ascending=False).head(3)
        for _, row in top.iterrows():
            conf = confidence_from_sample_size(len(df), float(row["roi"]))
            insights.append(
                Insight(
                    title=f"High ROI outlier: {row.get('title')}",
                    category="Anomaly",
                    severity=Severity.OPPORTUNITY,
                    description=f"{row.get('title')} has ROI={row.get('roi'):.2f} (revenue ${int(row.get('revenue') or 0):,}).",
                    why_it_matters="High ROI films may indicate profitable low-cost strategies or breakout hits.",
                    confidence_score=conf,
                    supporting_metrics={"tmdb_id": row.get("tmdb_id"), "roi": float(row.get("roi")), "budget": int(row.get("budget") or 0)},
                )
            )

        # low ROI / disasters
        low = df.sort_values("roi", ascending=True).head(3)
        for _, row in low.iterrows():
            insights.append(
                Insight(
                    title=f"Low ROI film: {row.get('title')}",
                    category="Anomaly",
                    severity=Severity.WARNING,
                    description=f"{row.get('title')} has low ROI={row.get('roi'):.2f} (budget ${int(row.get('budget') or 0):,}).",
                    why_it_matters="Low ROI can indicate overruns or poor market fit; investigate marketing and distribution decisions.",
                    confidence_score=confidence_from_sample_size(len(df), float(row["roi"])),
                    supporting_metrics={"tmdb_id": row.get("tmdb_id"), "roi": float(row.get("roi")), "budget": int(row.get("budget") or 0)},
                )
            )

        return insights
