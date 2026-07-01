from __future__ import annotations

from datetime import datetime
from typing import Iterator, List, Optional

from ingestion.base.base_extractor import BaseExtractor
from ingestion.base.types import RawRecord
from ingestion.clients.omdb_client import OMDbClient
from ingestion.utils.logging_config import get_logger

logger = get_logger(__name__)


class OMDBExtractor(BaseExtractor):
    """Extractor for OMDb enrichment data."""

    def __init__(self, imdb_ids: Optional[List[str]] = None, api_key: Optional[str] = None, client: OMDbClient | None = None) -> None:
        super().__init__(source_system='omdb')
        self.imdb_ids = imdb_ids or []
        self.client = client or OMDbClient(api_key=api_key)

    def extract(
        self,
        incremental: bool = False,
        last_run_at: Optional[datetime] = None,
    ) -> Iterator[RawRecord]:
        logger.info('Running OMDb extraction for %s IMDb IDs', len(self.imdb_ids))
        for imdb_id in self.imdb_ids:
            response = self.client.fetch_by_imdb_id(imdb_id)
            yield RawRecord(
                source_system=self.source_system,
                source_record_id=imdb_id,
                payload=response,
                extracted_at=datetime.utcnow(),
                load_id='pending',
            )

    def get_last_updated_at(self) -> Optional[datetime]:
        return None
