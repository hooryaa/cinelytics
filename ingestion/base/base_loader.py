from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Iterator, Optional

from ingestion.base.types import LoadResult, RawRecord


class BaseLoader(ABC):
    """Abstract loader interface for destination-agnostic loading."""

    destination_name: str

    def __init__(self, destination_name: str) -> None:
        self.destination_name = destination_name

    @abstractmethod
    def load(
        self,
        records: Iterator[RawRecord],
        run_id: Optional[str] = None,
    ) -> LoadResult:
        """Load records into the destination and return load metrics."""

    def build_load_result(
        self,
        loaded_at: datetime,
        inserted_rows: int,
        updated_rows: int,
        rejected_rows: int,
        run_id: Optional[str] = None,
        load_id: Optional[str] = None,
    ) -> LoadResult:
        return LoadResult(
            source_system=self.destination_name,
            loaded_at=loaded_at,
            inserted_rows=inserted_rows,
            updated_rows=updated_rows,
            rejected_rows=rejected_rows,
            run_id=run_id,
            load_id=load_id,
        )
