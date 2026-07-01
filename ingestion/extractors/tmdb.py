from __future__ import annotations

from datetime import datetime
from typing import Iterator, Optional

from ingestion.base.base_extractor import BaseExtractor
from ingestion.base.types import RawRecord
from ingestion.clients.tmdb_client import TMDBClient
from ingestion.utils.logging_config import get_logger

logger = get_logger(__name__)


class TMDBExtractor(BaseExtractor):
    """Extractor for The Movie Database (TMDB) API."""

    def __init__(self, api_key: Optional[str] = None, client: TMDBClient | None = None) -> None:
        super().__init__(source_system='tmdb')
        self.client = client or TMDBClient(api_key=api_key)

    def extract(
        self,
        incremental: bool = False,
        last_run_at: Optional[datetime] = None,
    ) -> Iterator[RawRecord]:
        logger.info('Running TMDB extraction; incremental=%s', incremental)
        page = 1
        while True:
            movies = self.client.fetch_popular_movies(page=page)
            if not movies:
                break
            for movie in movies:
                yield RawRecord(
                    source_system=self.source_system,
                    source_record_id=str(movie.get('id')),
                    payload=movie,
                    extracted_at=datetime.utcnow(),
                    load_id='pending',
                )
            page += 1
            if len(movies) < 20:
                break

    def get_last_updated_at(self) -> Optional[datetime]:
        return None
