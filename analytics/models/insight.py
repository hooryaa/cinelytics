from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class Severity(str, Enum):
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    OPPORTUNITY = "OPPORTUNITY"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    ANOMALY = "ANOMALY"


class Insight(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    category: str
    severity: Severity = Severity.INFO
    priority: int = 50
    description: str
    why_it_matters: str
    metric: Optional[str] = None
    metric_unit: Optional[str] = None
    confidence_score: float = 0.0
    supporting_metrics: Dict[str, Any] = Field(default_factory=dict)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    sql_reference: Optional[str] = None

    class Config:
        use_enum_values = True
