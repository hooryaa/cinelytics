from __future__ import annotations

import uuid
from datetime import datetime


def build_run_id() -> str:
    """Return a UUID string suitable for tracing a pipeline run."""
    return str(uuid.uuid4())


def current_timestamp() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.utcnow()
