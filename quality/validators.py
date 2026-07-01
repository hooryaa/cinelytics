from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Mapping

import jsonschema
from pydantic import ValidationError


class ValidationResult:
    def __init__(self, is_valid: bool, normalized_payload: dict[str, Any], errors: list[str]):
        self.is_valid = is_valid
        self.normalized_payload = normalized_payload
        self.errors = errors


def validate_schema(instance: dict, schema: dict) -> None:
    """Validate a JSON-like payload against a JSON Schema."""
    jsonschema.validate(instance=instance, schema=schema)


def validate_movie_payload(payload: Mapping[str, Any]) -> ValidationResult:
    """Validate and normalize a TMDB-like movie payload before persistence."""
    errors: list[str] = []
    if not isinstance(payload, Mapping):
        return ValidationResult(False, {}, ['payload must be a mapping'])

    tmdb_id = payload.get('id')
    if tmdb_id in (None, ''):
        errors.append('id is required')
    else:
        try:
            tmdb_id = int(tmdb_id)
        except (TypeError, ValueError):
            errors.append('id must be an integer')

    title = payload.get('title')
    if not isinstance(title, str) or not title.strip():
        errors.append('title is required')

    release_date = payload.get('release_date')
    normalized_release_date = None
    if release_date:
        try:
            normalized_release_date = datetime.fromisoformat(str(release_date).replace('Z', '+00:00')).date().isoformat()
        except ValueError:
            errors.append('release_date is invalid')

    budget = payload.get('budget')
    if budget is not None:
        try:
            budget = int(budget)
        except (TypeError, ValueError):
            errors.append('budget must be numeric')
        else:
            if budget < 0:
                errors.append('budget must be >= 0')

    revenue = payload.get('revenue')
    if revenue is not None:
        try:
            revenue = int(revenue)
        except (TypeError, ValueError):
            errors.append('revenue must be numeric')
        else:
            if revenue < 0:
                errors.append('revenue must be >= 0')

    genres = [item.get('name') for item in payload.get('genres', []) if isinstance(item, Mapping) and item.get('name')]
    production_companies = [item.get('name') for item in payload.get('production_companies', []) if isinstance(item, Mapping) and item.get('name')]
    director = payload.get('director')
    if director is not None and not isinstance(director, str):
        director = None

    main_cast = [
        cast_member for cast_member in payload.get('main_cast', [])
        if isinstance(cast_member, str) and cast_member.strip()
    ]

    normalized_payload = {
        'tmdb_id': tmdb_id,
        'title': title.strip() if isinstance(title, str) else title,
        'original_title': payload.get('original_title'),
        'release_date': normalized_release_date,
        'budget': budget,
        'revenue': revenue,
        'runtime': payload.get('runtime'),
        'original_language': payload.get('original_language'),
        'overview': payload.get('overview'),
        'genres': genres,
        'production_companies': production_companies,
        'production_countries': payload.get('production_countries', []),
        'popularity': payload.get('popularity', 0),
        'vote_average': payload.get('vote_average', 0),
        'vote_count': payload.get('vote_count', 0),
        'poster_path': payload.get('poster_path'),
        'imdb_id': payload.get('imdb_id'),
        'director': director,
        'main_cast': main_cast,
    }

    return ValidationResult(is_valid=not errors, normalized_payload=normalized_payload, errors=errors)


def validate_json_payload(payload: str) -> dict[str, Any]:
    """Validate a JSON string and return a parsed object."""
    try:
        return json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError(f'malformed JSON: {exc}') from exc
