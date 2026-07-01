from __future__ import annotations

from datetime import datetime
from typing import Iterator, Optional

from database.repository import PostgresRepository
from ingestion.base.base_loader import BaseLoader
from ingestion.base.types import LoadResult, RawRecord
from ingestion.utils.logging_config import get_logger

logger = get_logger(__name__)


class PostgresLoader(BaseLoader):
    """Repository-backed loader for PostgreSQL bronze tables."""

    def __init__(self, destination_name: str = 'postgres', repository: PostgresRepository | None = None) -> None:
        super().__init__(destination_name=destination_name)
        self.repository = repository or PostgresRepository()

    def load(
        self,
        records: Iterator[RawRecord],
        run_id: Optional[str] = None,
    ) -> LoadResult:
        inserted_rows = 0
        updated_rows = 0
        rejected_rows = 0
        load_id = run_id
        loaded_at = datetime.utcnow()

        for record in records:
            try:
                self.repository.insert_raw_movie(
                    source_system=record.source_system,
                    source_record_id=record.source_record_id,
                    payload=record.payload,
                    extracted_at=record.extracted_at,
                    load_id=load_id or 'pending',
                    batch_id=record.batch_id,
                    metadata=record.metadata,
                )
                inserted_rows += 1
            except Exception as exc:
                logger.error('Failed to load record %s: %s', record.source_record_id, exc)
                rejected_rows += 1

        return self.build_load_result(
            loaded_at=loaded_at,
            inserted_rows=inserted_rows,
            updated_rows=updated_rows,
            rejected_rows=rejected_rows,
            run_id=run_id,
            load_id=load_id,
        )
