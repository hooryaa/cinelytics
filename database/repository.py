from __future__ import annotations

import hashlib
import json
import logging
from contextlib import contextmanager
from datetime import datetime
from typing import Any
from urllib.parse import urlparse, urlunparse

import psycopg2

from config.database import database

logger = logging.getLogger(__name__)


class PostgresRepository:
    """Transactional PostgreSQL repository for bronze, staging, and audit data."""

    def __init__(self, connection_string: str = database.url):
        self.connection_string = connection_string

    def _connect(self):
        try:
            return psycopg2.connect(self.connection_string)
        except psycopg2.OperationalError as exc:
            message = str(exc).lower()
            if database.allow_localhost_fallback and 'could not translate host name "postgres"' in message:
                parsed = urlparse(self.connection_string)
                if parsed.hostname == 'postgres':
                    user = parsed.username or ''
                    password = parsed.password or ''
                    auth = f"{user}:{password}" if user and password else user or ''
                    netloc = f"{auth}@localhost" if auth else 'localhost'
                    if parsed.port:
                        netloc = f"{netloc}:{parsed.port}"
                    fallback_url = urlunparse(parsed._replace(netloc=netloc))
                    logger.warning(
                        'Postgres host "postgres" could not be resolved; retrying with localhost fallback because ALLOW_LOCALHOST_FALLBACK is enabled.',
                    )
                    return psycopg2.connect(fallback_url)
            raise

    @contextmanager
    def _transaction(self):
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                yield cur
            commit = getattr(conn, 'commit', None)
            if callable(commit):
                commit()
        except Exception:
            rollback = getattr(conn, 'rollback', None)
            if callable(rollback):
                rollback()
            raise
        finally:
            close = getattr(conn, 'close', None)
            if callable(close):
                close()

    def initialize_schema(self) -> None:
        schema_sql = """
        CREATE SCHEMA IF NOT EXISTS raw;
        CREATE SCHEMA IF NOT EXISTS staging;
        CREATE SCHEMA IF NOT EXISTS mart;
        CREATE SCHEMA IF NOT EXISTS audit;
        """
        self.execute(schema_sql)

    def execute(self, sql: str, params: tuple | None = None) -> None:
        logger.debug('Executing SQL: %s params=%s', sql, params)
        with self._transaction() as cur:
            cur.execute(sql, params or ())

    def fetch_all(self, sql: str, params: tuple | None = None) -> list[dict[str, Any]]:
        logger.debug('Fetching SQL: %s params=%s', sql, params)
        return self._query_dicts(sql, params)

    def _query_dicts(self, sql: str, params: tuple | None = None) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, params or ())
                columns = [col[0] for col in cur.description] if cur.description else []
                return [dict(zip(columns, row)) for row in cur.fetchall()]
        finally:
            close = getattr(conn, 'close', None)
            if callable(close):
                close()

    def _fetch_one_dict(self, sql: str, params: tuple | None = None) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, params or ())
                row = cur.fetchone()
                if not row:
                    return None
                columns = [col[0] for col in cur.description] if cur.description else []
                return dict(zip(columns, row))
        finally:
            close = getattr(conn, 'close', None)
            if callable(close):
                close()

    @staticmethod
    def calculate_hash(payload: dict[str, Any]) -> str:
        normalized = "|".join(str(payload.get(key, '')) for key in sorted(payload))
        return hashlib.sha256(normalized.encode('utf-8')).hexdigest()

    def insert_raw_movie(
        self,
        *,
        source_system: str,
        source_record_id: str,
        payload: dict[str, Any],
        extracted_at: datetime | str,
        load_id: str,
        batch_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> int:
        extracted_at_value = extracted_at if isinstance(extracted_at, datetime) else datetime.fromisoformat(str(extracted_at))
        record_hash = self.calculate_hash(payload)
        sql = """
            INSERT INTO raw.movies (
                source_system, source_record_id, raw_payload, record_hash, extracted_at, load_id, batch_id, metadata
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (source_system, source_record_id) DO UPDATE SET
                raw_payload = EXCLUDED.raw_payload,
                record_hash = EXCLUDED.record_hash,
                updated_at = CURRENT_TIMESTAMP,
                load_id = EXCLUDED.load_id
            RETURNING id
        """
        params = (
            source_system,
            source_record_id,
            json.dumps(payload),
            record_hash,
            extracted_at_value,
            load_id,
            batch_id,
            json.dumps(metadata or {}),
        )
        with self._transaction() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
        return int(row[0]) if row else 0

    def upsert_movie(self, payload: dict[str, Any]) -> int:
        sql = """
            INSERT INTO staging.movies (
                tmdb_id, imdb_id, title, original_title, release_date, release_year, budget, revenue,
                vote_count, vote_average, popularity, genres, production_companies, production_countries,
                language, runtime, original_language, director, main_cast, has_financial_data, quality_flags
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
            ON CONFLICT (tmdb_id) DO UPDATE SET
                imdb_id = EXCLUDED.imdb_id,
                title = EXCLUDED.title,
                original_title = EXCLUDED.original_title,
                release_date = EXCLUDED.release_date,
                release_year = EXCLUDED.release_year,
                budget = EXCLUDED.budget,
                revenue = EXCLUDED.revenue,
                vote_count = EXCLUDED.vote_count,
                vote_average = EXCLUDED.vote_average,
                popularity = EXCLUDED.popularity,
                genres = EXCLUDED.genres,
                production_companies = EXCLUDED.production_companies,
                production_countries = EXCLUDED.production_countries,
                language = EXCLUDED.language,
                runtime = EXCLUDED.runtime,
                original_language = EXCLUDED.original_language,
                director = EXCLUDED.director,
                main_cast = EXCLUDED.main_cast,
                has_financial_data = EXCLUDED.has_financial_data,
                quality_flags = EXCLUDED.quality_flags
            RETURNING movie_sk
        """
        params = (
            payload.get('tmdb_id'),
            payload.get('imdb_id'),
            payload.get('title'),
            payload.get('original_title'),
            payload.get('release_date'),
            payload.get('release_year'),
            payload.get('budget'),
            payload.get('revenue'),
            payload.get('vote_count'),
            payload.get('vote_average'),
            payload.get('popularity'),
            payload.get('genres'),
            payload.get('production_companies'),
            payload.get('production_countries'),
            payload.get('language'),
            payload.get('runtime'),
            payload.get('original_language'),
            payload.get('director'),
            payload.get('main_cast'),
            payload.get('has_financial_data'),
            json.dumps(payload.get('quality_flags') or {}),
        )
        with self._transaction() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
        return int(row[0]) if row else 0

    def get_movie_by_tmdb_id(self, tmdb_id: int) -> dict[str, Any] | None:
        sql = 'SELECT * FROM staging.movies WHERE tmdb_id = %s'
        return self._fetch_one_dict(sql, (tmdb_id,))

    def save_pipeline_run(
        self,
        *,
        pipeline_run_id: str,
        dag_id: str,
        run_id: str,
        source_system: str,
        started_at: datetime,
        completed_at: datetime | None,
        duration_seconds: float | None,
        status: str,
        records_extracted: int,
        records_loaded: int,
        records_updated: int,
        records_rejected: int,
        error_message: str | None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        sql = """
            INSERT INTO audit.pipeline_runs (
                pipeline_run_id, dag_id, run_id, source_system, started_at, completed_at, duration_seconds,
                status, records_extracted, records_loaded, records_updated, records_rejected, error_message, metadata
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            pipeline_run_id,
            dag_id,
            run_id,
            source_system,
            started_at,
            completed_at,
            duration_seconds,
            status,
            records_extracted,
            records_loaded,
            records_updated,
            records_rejected,
            error_message,
            json.dumps(metadata or {}),
        )
        self.execute(sql, params)

    def save_api_metrics(
        self,
        *,
        source_system: str,
        endpoint: str,
        status_code: int | None,
        response_time_ms: int | None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        sql = """
            INSERT INTO audit.api_request_metrics (source_system, endpoint, status_code, response_time_ms, metadata)
            VALUES (%s, %s, %s, %s, %s)
        """
        params = (source_system, endpoint, status_code, response_time_ms, json.dumps(metadata or {}))
        self.execute(sql, params)
