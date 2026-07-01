from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from analytics.models.insight import Insight


class BaseAnalyzer(ABC):
    @abstractmethod
    def analyze(self, repository) -> List[Insight]:
        raise NotImplementedError
