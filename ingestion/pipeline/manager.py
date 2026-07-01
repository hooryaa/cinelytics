from __future__ import annotations

from datetime import datetime
from typing import Iterator, Optional

from ingestion.base.base_extractor import BaseExtractor
from ingestion.base.base_loader import BaseLoader
from ingestion.base.types import LoadResult, RawRecord
from ingestion.utils.logging_config import get_logger
from ingestion.utils.metadata import build_run_id, current_timestamp

logger = get_logger(__name__)


class PipelineManager:
    """Orchestrates ingestion runs for generic extractors and loaders."""

    def __init__(self, run_id: Optional[str] = None) -> None:
        self.run_id = run_id or build_run_id()
        self.started_at = current_timestamp()

    def run(
        self,
        extractor: BaseExtractor,
        loader: BaseLoader,
        incremental: bool = False,
        last_run_at: Optional[datetime] = None,
    ) -> LoadResult:
        """Execute extraction and loading, returning load metrics."""
        logger.info(
            'Starting ingestion run %s for source %s',
            self.run_id,
            extractor.source_system,
        )

        records = extractor.extract(incremental=incremental, last_run_at=last_run_at)
        load_result = loader.load(records, run_id=self.run_id)

        logger.info(
            'Completed ingestion run %s: inserted=%s updated=%s rejected=%s',
            self.run_id,
            load_result.inserted_rows,
            load_result.updated_rows,
            load_result.rejected_rows,
        )
        return load_result
