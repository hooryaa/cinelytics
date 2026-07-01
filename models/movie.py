from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Movie:
    tmdb_id: int
    title: str
    release_date: Optional[date]
    budget: Optional[int]
    revenue: Optional[int]
    runtime: Optional[int]
    overview: Optional[str]
    genres: list[str]
    production_companies: list[str]
    popularity: float
    vote_average: float
    vote_count: int
