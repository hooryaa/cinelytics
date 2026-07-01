import os
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

OMDB_API_KEY = os.getenv('OMDB_API_KEY')
OMDB_BASE_URL = 'http://www.omdbapi.com/'

class OMDBExtractor:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or OMDB_API_KEY
        self.session = requests.Session()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _get(self, params: dict) -> dict:
        params = params.copy()
        params['apikey'] = self.api_key
        response = self.session.get(OMDB_BASE_URL, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    def get_movie_ratings(self, imdb_id: str) -> dict:
        return self._get({'i': imdb_id, 'plot': 'short', 'r': 'json'})
