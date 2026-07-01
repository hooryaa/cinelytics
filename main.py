from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone
from uuid import uuid4

from config.logging import configure_logging
from config.settings import get_settings
from database.repository import PostgresRepository
from ingestion.clients.omdb_client import OMDbClient
from ingestion.clients.tmdb_client import TMDBClient
from ingestion.transformers.movie import build_silver_movie
from quality.validators import validate_movie_payload

logger = logging.getLogger('cinelytics.main')


def run_pipeline(limit: int | None = None) -> dict[str, int | str]:
    settings = get_settings(require_api_keys=True)
    configure_logging(settings.log_level)
    repository = PostgresRepository(settings.database_url)
    repository.initialize_schema()

    tmdb_client = TMDBClient(api_key=settings.tmdb_api_key)
    omdb_client = OMDbClient(api_key=settings.omdb_api_key) if settings.omdb_api_key else None

    pipeline_run_id = str(uuid4())
    started_at = datetime.now(timezone.utc)
    repository.save_pipeline_run(
        pipeline_run_id=pipeline_run_id,
        dag_id='manual_pipeline',
        run_id='manual',
        source_system='tmdb',
        started_at=started_at,
        completed_at=None,
        duration_seconds=None,
        status='running',
        records_extracted=0,
        records_loaded=0,
        records_updated=0,
        records_rejected=0,
        error_message=None,
        metadata={'limit': limit},
    )

    records_extracted = 0
    records_loaded = 0
    records_rejected = 0
    try:
        movies = tmdb_client.fetch_popular_movies(page=1, limit=limit)
        records_extracted = len(movies)
        for movie in movies:
            movie_id = movie.get('id')
            if not movie_id:
                records_rejected += 1
                continue

            details = tmdb_client.fetch_movie_details(int(movie_id))
            credits = details.get('credits', {})
            director = None
            for crew_member in credits.get('crew', []) or []:
                if crew_member.get('job') == 'Director':
                    director = crew_member.get('name')
                    break
            main_cast = [member.get('name') for member in (credits.get('cast') or []) if member.get('name')][:8]

            enriched_payload = {
                **details,
                'director': director,
                'main_cast': main_cast,
            }

            validation = validate_movie_payload(enriched_payload)
            if not validation.is_valid:
                logger.warning('Rejected movie %s: %s', movie_id, validation.errors)
                records_rejected += 1
                continue

            movie_payload = validation.normalized_payload
            imdb_id = movie_payload.get('imdb_id')

            repository.insert_raw_movie(
                source_system='tmdb',
                source_record_id=str(movie_id),
                payload=movie_payload,
                extracted_at=datetime.now(timezone.utc),
                load_id=pipeline_run_id,
                metadata={'source': 'tmdb'},
            )

            omdb_payload = None
            if omdb_client and imdb_id:
                try:
                    omdb_payload = omdb_client.fetch_by_imdb_id(imdb_id)
                    repository.save_api_metrics(
                        source_system='omdb',
                        endpoint='/movie',
                        status_code=200,
                        response_time_ms=100,
                        metadata={'imdb_id': imdb_id},
                    )
                except Exception as exc:
                    logger.info('OMDb enrichment skipped for %s: %s', imdb_id, exc)

            silver_payload = build_silver_movie(movie_payload, omdb_payload)
            repository.upsert_movie(silver_payload)
            records_loaded += 1

        completed_at = datetime.now(timezone.utc)
        duration_seconds = round((completed_at - started_at).total_seconds(), 2)
        repository.save_pipeline_run(
            pipeline_run_id=pipeline_run_id,
            dag_id='manual_pipeline',
            run_id='manual',
            source_system='tmdb',
            started_at=started_at,
            completed_at=completed_at,
            duration_seconds=duration_seconds,
            status='completed',
            records_extracted=records_extracted,
            records_loaded=records_loaded,
            records_updated=0,
            records_rejected=records_rejected,
            error_message=None,
            metadata={'limit': limit},
        )
        return {
            'pipeline_run_id': pipeline_run_id,
            'records_extracted': records_extracted,
            'records_loaded': records_loaded,
            'records_rejected': records_rejected,
        }
    except Exception as exc:
        repository.save_pipeline_run(
            pipeline_run_id=pipeline_run_id,
            dag_id='manual_pipeline',
            run_id='manual',
            source_system='tmdb',
            started_at=started_at,
            completed_at=datetime.now(timezone.utc),
            duration_seconds=None,
            status='failed',
            records_extracted=records_extracted,
            records_loaded=records_loaded,
            records_updated=0,
            records_rejected=records_rejected,
            error_message=str(exc),
            metadata={'limit': limit},
        )
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the CINELYTICS ingestion pipeline')
    parser.add_argument('--limit', type=int, default=5, help='Number of TMDB movies to ingest')
    args = parser.parse_args()
    try:
        result = run_pipeline(limit=args.limit)
        print(result)
    except Exception as exc:  # pragma: no cover - CLI error handling
        logger.exception('Pipeline failed: %s', exc)
        sys.exit(1)
