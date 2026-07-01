from analytics.analyzers.revenue import RevenueAnalyzer


class DummyRepo:
    def fetch_all(self, sql: str):
        # return a small sample
        return [
            {"tmdb_id": 1, "title": "A", "revenue": 1000000, "budget": 100000, "genres": ["Action"], "director": "X"},
            {"tmdb_id": 2, "title": "B", "revenue": 500000, "budget": 50000, "genres": ["Horror"], "director": "Y"},
            {"tmdb_id": 3, "title": "C", "revenue": 2000000, "budget": 800000, "genres": ["Action"], "director": "X"},
        ]


def test_revenue_analyzer_produces_insights():
    repo = DummyRepo()
    ra = RevenueAnalyzer()
    insights = ra.analyze(repo)
    assert isinstance(insights, list)
    assert any("genre" in (ins.supporting_metrics or {}) for ins in insights)
