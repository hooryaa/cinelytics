from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping


def build_silver_movie(movie_payload: Mapping[str, Any], omdb_payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
    release_date = None
    if movie_payload.get('release_date'):
        try:
            release_date = datetime.fromisoformat(str(movie_payload['release_date']).replace('Z', '+00:00')).date()
        except ValueError:
            release_date = None

    quality_flags: dict[str, Any] = {
        'missing_imdb': omdb_payload is None,
        'budget_present': movie_payload.get('budget') is not None,
        'revenue_present': movie_payload.get('revenue') is not None,
    }
    return {
        'tmdb_id': int(movie_payload['tmdb_id']),
        'imdb_id': movie_payload.get('imdb_id'),
        'title': movie_payload.get('title'),
        'original_title': movie_payload.get('original_title'),
        'release_date': release_date,
        'release_year': release_date.year if release_date else None,
        'budget': movie_payload.get('budget'),
        'revenue': movie_payload.get('revenue'),
        'vote_count': movie_payload.get('vote_count'),
        'vote_average': movie_payload.get('vote_average'),
        'popularity': movie_payload.get('popularity'),
        'genres': movie_payload.get('genres') or [],
        'production_companies': movie_payload.get('production_companies') or [],
        'production_countries': movie_payload.get('production_countries') or [],
        'language': movie_payload.get('language'),
        'runtime': movie_payload.get('runtime'),
        'original_language': movie_payload.get('original_language'),
        'director': movie_payload.get('director'),
        'main_cast': movie_payload.get('main_cast') or [],
        'has_financial_data': bool(movie_payload.get('budget') is not None and movie_payload.get('revenue') is not None),
        'quality_flags': quality_flags,
    }
