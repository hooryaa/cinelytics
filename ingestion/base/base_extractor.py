from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Iterator, Optional

from ingestion.base.types import ExtractionResult, RawRecord


class BaseExtractor(ABC):
    """Generic abstract extractor for source-agnostic ingestion."""

    source_system: str

    def __init__(self, source_system: str) -> None:
        self.source_system = source_system

    @abstractmethod
    def extract(
        self,
        incremental: bool = False,
        last_run_at: Optional[datetime] = None,
    ) -> Iterator[RawRecord]:
        """Yield raw records for ingestion."""

    @abstractmethod
    def get_last_updated_at(self) -> Optional[datetime]:
        """Return the last updated timestamp for incremental extraction."""

    def build_extraction_result(
        self,
        extracted_at: datetime,
        total_records: int,
        incremental: bool,
        last_run_at: Optional[datetime] = None,
        run_id: Optional[str] = None,
    ) -> ExtractionResult:
        return ExtractionResult(
            source_system=self.source_system,
            extracted_at=extracted_at,
            total_records=total_records,
            incremental=incremental,
            last_run_at=last_run_at,
            run_id=run_id,
        )
