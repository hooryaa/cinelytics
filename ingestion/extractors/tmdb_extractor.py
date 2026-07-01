import os
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

TMDB_API_KEY = os.getenv('TMDB_API_KEY')
TMDB_BASE_URL = 'https://api.themoviedb.org/3'

class TMDBExtractor:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or TMDB_API_KEY
        self.session = requests.Session()
        self.session.params = {'api_key': self.api_key, 'language': 'en-US'}

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _get(self, endpoint: str, params: dict = None) -> dict:
        url = f'{TMDB_BASE_URL}{endpoint}'
        response = self.session.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    def get_movie_details(self, movie_id: int) -> dict:
        return self._get(f'/movie/{movie_id}', params={'append_to_response': 'credits,keywords'})

    def search_movie(self, title: str) -> dict:
        return self._get('/search/movie', params={'query': title, 'page': 1})
