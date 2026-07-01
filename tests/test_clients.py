import unittest
from unittest.mock import patch

from ingestion.clients.tmdb_client import TMDBClient


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError('request failed')

    def json(self):
        return self._payload


class ClientTests(unittest.TestCase):
    @patch('ingestion.clients.tmdb_client.requests.Session.get')
    def test_tmdb_client_fetches_popular_movies(self, mock_get) -> None:
        mock_get.return_value = FakeResponse({'results': [{'id': 1, 'title': 'Test Movie'}]})

        client = TMDBClient(api_key='tmdb-key')
        movies = client.fetch_popular_movies(page=1)

        self.assertEqual(len(movies), 1)
        self.assertEqual(movies[0]['title'], 'Test Movie')


if __name__ == '__main__':
    unittest.main()
