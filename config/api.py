from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from config.settings import settings


@dataclass(frozen=True)
class ApiSettings:
    tmdb_api_key: Optional[str]
    omdb_api_key: Optional[str]


api = ApiSettings(
    tmdb_api_key=settings.tmdb_api_key,
    omdb_api_key=settings.omdb_api_key,
)
