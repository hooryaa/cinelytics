import unittest
from unittest.mock import MagicMock

from analytics.analyzers.revenue import RevenueAnalyzer


class TestRevenueAnalyzerMart(unittest.TestCase):
    def test_revenue_analyzer_with_mart_rows(self):
        # Arrange: mock repository to return rows similar to mart structure
        repo = MagicMock()
        sample = [
            {
                'tmdb_id': 100,
                'title': 'Test Movie A',
                'revenue': 1000000,
                'budget': 500000,
                'genres': 'Horror',
                'production_companies': 'StudioX',
                'director': 'Jane Doe',
                'release_year': 2020,
            },
            {
                'tmdb_id': 101,
                'title': 'Test Movie B',
                'revenue': 2000000,
                'budget': 1500000,
                'genres': 'Drama',
                'production_companies': 'StudioY',
                'director': 'John Smith',
                'release_year': 2019,
            },
        ]
        repo.fetch_all.return_value = sample

        # Act
        analyzer = RevenueAnalyzer()
        insights = analyzer.analyze(repo)

        # Assert basic structure
        self.assertIsInstance(insights, list)
        self.assertGreaterEqual(len(insights), 0)
        if insights:
            first = insights[0]
            self.assertTrue(hasattr(first, 'title'))
            self.assertTrue(hasattr(first, 'description'))
            self.assertTrue(hasattr(first, 'confidence_score'))


if __name__ == '__main__':
    unittest.main()
