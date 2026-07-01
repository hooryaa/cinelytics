import unittest
from unittest.mock import patch

from database.repository import PostgresRepository


class DummyCursor:
    def __init__(self):
        self.executed_sql = None

    def execute(self, sql, params=None):
        self.executed_sql = (sql, params)

    def fetchone(self):
        return (42,)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class DummyConnection:
    def __init__(self, cursor):
        self.cursor_obj = cursor

    def cursor(self):
        return self.cursor_obj

    def commit(self):
        return None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class RepositoryTests(unittest.TestCase):
    @patch('database.repository.psycopg2.connect')
    def test_insert_raw_movie_returns_row_id(self, mock_connect) -> None:
        cursor = DummyCursor()
        mock_connect.return_value = DummyConnection(cursor)

        repository = PostgresRepository('postgresql://postgres:secret@localhost:5432/cinelytics')
        row_id = repository.insert_raw_movie(
            source_system='tmdb',
            source_record_id='1',
            payload={'id': 1, 'title': 'Test'},
            extracted_at='2024-01-01T00:00:00',
            load_id='load-1',
        )

        self.assertEqual(row_id, 42)
        self.assertIn('raw.movies', cursor.executed_sql[0])


if __name__ == '__main__':
    unittest.main()
