from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTransformer(ABC):
    """Abstract transformer for normalized payloads."""

    @abstractmethod
    def transform(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Return a cleaned record ready for the silver or gold layer."""
        raise NotImplementedError
