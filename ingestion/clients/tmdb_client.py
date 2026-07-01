from __future__ import annotations

import logging
import time
from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import Settings, get_settings

logger = logging.getLogger(__name__)


class TMDBClient:
    """Reusable TMDB API client with retries, backoff, and rate limiting."""

    def __init__(self, api_key: str | None = None, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.api_key = api_key or self.settings.tmdb_api_key
        self.session = requests.Session()
        self.session.headers.update({'Accept': 'application/json'})

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _request(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.settings.tmdb_base_url}{path}"
        query_params = {'api_key': self.api_key, 'language': 'en-US'}
        if params:
            query_params.update(params)
        start = time.perf_counter()
        response = self.session.get(url, params=query_params, timeout=self.settings.request_timeout_seconds)
        response.raise_for_status()
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.info('TMDB request to %s completed in %sms', path, elapsed_ms)
        time.sleep(self.settings.rate_limit_delay_seconds)
        return response.json()

    def fetch_popular_movies(self, page: int = 1, limit: int | None = None) -> list[dict[str, Any]]:
        movies: list[dict[str, Any]] = []
        current_page = page
        while True:
            payload = self._request('/movie/popular', params={'page': current_page})
            results = payload.get('results', [])
            movies.extend(results)
            if limit is not None and len(movies) >= limit:
                return movies[:limit]
            if current_page >= int(payload.get('total_pages', current_page)):
                break
            current_page += 1
        return movies

    def fetch_movie_details(self, movie_id: int) -> dict[str, Any]:
        return self._request(f'/movie/{movie_id}', params={'append_to_response': 'credits'})
