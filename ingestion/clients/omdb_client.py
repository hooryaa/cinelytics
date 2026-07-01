from __future__ import annotations

import logging
import time
from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import Settings, get_settings

logger = logging.getLogger(__name__)


class OMDbClient:
    """Reusable OMDb API client with retries, backoff, and rate limiting."""

    def __init__(self, api_key: str | None = None, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.api_key = api_key or self.settings.omdb_api_key
        self.session = requests.Session()
        self.session.headers.update({'Accept': 'application/json'})

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _request(self, params: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise ValueError('OMDB_API_KEY is required for OMDb enrichment.')
        start = time.perf_counter()
        response = self.session.get(self.settings.omdb_base_url, params=params, timeout=self.settings.request_timeout_seconds)
        response.raise_for_status()
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.info('OMDb request completed in %sms', elapsed_ms)
        time.sleep(self.settings.rate_limit_delay_seconds)
        return response.json()

    def fetch_by_imdb_id(self, imdb_id: str) -> dict[str, Any]:
        return self._request({'i': imdb_id, 'apikey': self.api_key, 'plot': 'short', 'r': 'json'})
