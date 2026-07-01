from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class RawRecord:
    """A generic raw record produced by an extractor."""

    source_system: str
    source_record_id: str
    payload: Dict[str, Any]
    extracted_at: datetime
    load_id: str
    batch_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExtractionResult:
    """Summary metrics from an extraction run."""

    source_system: str
    extracted_at: datetime
    total_records: int
    incremental: bool
    last_run_at: Optional[datetime] = None
    run_id: Optional[str] = None


@dataclass
class LoadResult:
    """Summary metrics from a loading run."""

    source_system: str
    loaded_at: datetime
    inserted_rows: int
    updated_rows: int
    rejected_rows: int
    run_id: Optional[str] = None
    load_id: Optional[str] = None
