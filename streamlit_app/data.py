from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd
from psycopg2 import DatabaseError, OperationalError
from database.repository import PostgresRepository

logger = logging.getLogger(__name__)


class DatabaseUnavailableError(RuntimeError):
    pass


class DatabaseQueryError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def get_repository() -> PostgresRepository:
    return PostgresRepository()


def fetch_df(sql: str, params: tuple | None = None) -> pd.DataFrame:
    repo = get_repository()
    try:
        rows = repo.fetch_all(sql, params)
    except OperationalError as exc:
        message = (
            'Unable to connect to the PostgreSQL database. '
            'Check POSTGRES_HOST / DATABASE_URL and confirm the database is running.'
        )
        logger.exception(message)
        raise DatabaseUnavailableError(message) from exc
    except DatabaseError as exc:
        message = (
            'A database query failed. Check that the warehouse schema is current ' 
            'and that the SQL model is valid.'
        )
        logger.exception(message)
        raise DatabaseQueryError(message) from exc
    return pd.DataFrame(rows)


def get_overview_metrics() -> dict[str, Any]:
    kpis_sql = """
    SELECT
        COUNT(DISTINCT f.movie_sk) AS movie_count,
        AVG(f.worldwide_revenue) AS avg_revenue,
        AVG(CASE WHEN f.production_budget > 0 THEN f.worldwide_revenue::float / f.production_budget END) AS avg_roi,
        MAX(f.vote_average) AS highest_rating,
        COUNT(DISTINCT d.year) AS release_year_count
    FROM mart.fact_box_office f
    JOIN mart.dim_date d ON d.date_key = f.release_date_key
    """
    df = fetch_df(kpis_sql)
    row = df.iloc[0] if not df.empty else {}

    top_genre_sql = """
    SELECT genre, AVG(worldwide_revenue) AS avg_revenue
    FROM mart.fact_movie_genre
    GROUP BY genre
    ORDER BY AVG(worldwide_revenue) DESC
    LIMIT 1
    """
    top_genre_df = fetch_df(top_genre_sql)
    top_genre = top_genre_df.iloc[0]['genre'] if not top_genre_df.empty else None

    top_studio_sql = """
    SELECT studio_name AS studio, SUM(worldwide_revenue) AS total_revenue
    FROM mart.dim_studio s
    JOIN mart.fact_box_office f ON f.tmdb_id = s.tmdb_id
    GROUP BY studio_name
    ORDER BY SUM(worldwide_revenue) DESC
    LIMIT 1
    """
    try:
        top_studio_df = fetch_df(top_studio_sql)
        top_studio = top_studio_df.iloc[0]['studio'] if not top_studio_df.empty else None
    except Exception:
        top_studio = None

    top_movie_sql = "SELECT title, worldwide_revenue as revenue FROM mart.fact_box_office ORDER BY worldwide_revenue DESC LIMIT 1"
    top_movie_df = fetch_df(top_movie_sql)
    top_movie = top_movie_df.iloc[0].to_dict() if not top_movie_df.empty else {}

    return {
        'movie_count': int(row.get('movie_count', 0) or 0),
        'avg_revenue': float(row.get('avg_revenue') or 0),
        'avg_roi': float(row.get('avg_roi') or 0),
        'most_profitable_genre': top_genre or 'N/A',
        'top_studio': top_studio or 'N/A',
        'highest_rated_movie': top_movie.get('title', 'N/A'),
        'highest_rated_value': float(row.get('highest_rating') or 0),
    }


def get_latest_pipeline_run() -> dict[str, Any] | None:
    sql = "SELECT * FROM audit.pipeline_runs ORDER BY started_at DESC LIMIT 1"
    df = fetch_df(sql)
    return df.iloc[0].to_dict() if not df.empty else None


def get_revenue_by_genre() -> pd.DataFrame:
    sql = """
    SELECT genre, SUM(worldwide_revenue) AS total_revenue, AVG(worldwide_revenue) AS avg_revenue, AVG(CASE WHEN production_budget > 0 THEN worldwide_revenue::float / production_budget END) AS avg_roi
    FROM mart.fact_movie_genre
    GROUP BY genre
    ORDER BY total_revenue DESC
    """
    return fetch_df(sql)


def get_budget_vs_revenue() -> pd.DataFrame:
    sql = "SELECT m.title, f.production_budget AS budget, f.worldwide_revenue AS revenue, d.year AS release_year, 0 as popularity FROM mart.fact_box_office f JOIN mart.dim_movie m ON m.movie_sk = f.movie_sk JOIN mart.dim_date d ON d.date_key = f.release_date_key WHERE f.production_budget IS NOT NULL AND f.worldwide_revenue IS NOT NULL"
    return fetch_df(sql)


def get_revenue_by_year() -> pd.DataFrame:
    sql = "SELECT d.year AS release_year, SUM(f.worldwide_revenue) AS total_revenue, AVG(f.worldwide_revenue) AS avg_revenue FROM mart.fact_box_office f JOIN mart.dim_date d ON d.date_key = f.release_date_key WHERE f.release_date_key IS NOT NULL GROUP BY d.year ORDER BY d.year"
    return fetch_df(sql)


def get_studio_metrics(limit: int = 10) -> pd.DataFrame:
    sql = """
    SELECT s.studio_name AS studio, COUNT(*) AS movie_count, SUM(f.worldwide_revenue) AS total_revenue, AVG(CASE WHEN f.production_budget > 0 THEN f.worldwide_revenue::float / f.production_budget END) AS avg_roi
    FROM mart.dim_studio s
    JOIN mart.fact_box_office f ON f.tmdb_id = s.tmdb_id
    GROUP BY s.studio_name
    ORDER BY total_revenue DESC
    LIMIT %s
    """
    return fetch_df(sql, (limit,))


def get_director_metrics(limit: int = 10) -> pd.DataFrame:
    sql = """
    SELECT director, COUNT(*) AS movie_count, AVG(vote_average) AS avg_rating, AVG(CASE WHEN production_budget > 0 THEN worldwide_revenue::float / production_budget END) AS avg_roi
    FROM mart.dim_director d
    JOIN mart.fact_box_office f ON f.tmdb_id = d.tmdb_id
    GROUP BY director
    ORDER BY AVG(CASE WHEN production_budget > 0 THEN worldwide_revenue::float / production_budget END) DESC
    LIMIT %s
    """
    return fetch_df(sql, (limit,))


def get_runtime_distribution() -> pd.DataFrame:
    sql = "SELECT runtime FROM mart.dim_movie WHERE runtime IS NOT NULL"
    return fetch_df(sql)


def get_studio_explorer_data(studios: list[str] | None = None, years: list[int] | None = None, languages: list[str] | None = None) -> pd.DataFrame:
    filters = []
    params: list[Any] = []
    if studios:
        filters.append("s.studio_name = ANY(%s)")
        params.append(studios)
    if years:
        filters.append("d.year = ANY(%s)")
        params.append(years)
    if languages:
        filters.append("m.original_language = ANY(%s)")
        params.append(languages)
    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ''
    sql = f"""
    SELECT s.studio_name AS studio, COUNT(*) AS movie_count, SUM(f.worldwide_revenue) AS total_revenue, AVG(CASE WHEN f.production_budget > 0 THEN f.worldwide_revenue::float / f.production_budget END) AS avg_roi, AVG(f.vote_average) AS avg_rating
    FROM mart.dim_studio s
    JOIN mart.fact_box_office f ON f.tmdb_id = s.tmdb_id
    JOIN mart.dim_movie m ON m.tmdb_id = f.tmdb_id
    JOIN mart.dim_date d ON d.date_key = f.release_date_key
    {where_clause}
    GROUP BY s.studio_name
    ORDER BY total_revenue DESC
    LIMIT 50
    """
    return fetch_df(sql, tuple(params) if params else None)


def get_genre_intelligence_data(years: list[int] | None = None, languages: list[str] | None = None, studios: list[str] | None = None, runtime_min: int | None = None, runtime_max: int | None = None) -> pd.DataFrame:
    filters = ["d.year IS NOT NULL"]
    params: list[Any] = []
    if years:
        filters.append("d.year = ANY(%s)")
        params.append(years)
    if languages:
        filters.append("m.original_language = ANY(%s)")
        params.append(languages)
    if runtime_min is not None:
        filters.append("m.runtime >= %s")
        params.append(runtime_min)
    if runtime_max is not None:
        filters.append("m.runtime <= %s")
        params.append(runtime_max)
    if studios:
        filters.append("s.studio_name = ANY(%s)")
        params.append(studios)
    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ''
    sql = f"""
    SELECT g.genre, COUNT(*) AS movie_count, AVG(f.production_budget) AS avg_budget, AVG(f.worldwide_revenue) AS avg_revenue, AVG(CASE WHEN f.production_budget > 0 THEN f.worldwide_revenue::float / f.production_budget END) AS avg_roi
    FROM mart.fact_movie_genre g
    JOIN mart.fact_box_office f ON g.tmdb_id = f.tmdb_id
    JOIN mart.dim_movie m ON m.tmdb_id = f.tmdb_id
    JOIN mart.dim_studio s ON s.tmdb_id = f.tmdb_id
    JOIN mart.dim_date d ON d.date_key = f.release_date_key
    {where_clause}
    GROUP BY g.genre
    ORDER BY avg_roi DESC
    """
    return fetch_df(sql, tuple(params) if params else None)


def get_operator_options() -> dict[str, list[Any]]:
    languages = fetch_df("SELECT DISTINCT original_language FROM mart.dim_movie WHERE original_language IS NOT NULL ORDER BY original_language")
    years = fetch_df("SELECT DISTINCT d.year AS release_year FROM mart.fact_box_office f JOIN mart.dim_date d ON d.date_key = f.release_date_key ORDER BY d.year")
    studios = fetch_df("SELECT DISTINCT studio_name AS studio FROM mart.dim_studio ORDER BY studio")
    return {
        'languages': sorted(languages['original_language'].dropna().astype(str).unique().tolist()),
        'years': sorted(int(x) for x in years['release_year'].dropna().unique().tolist()),
        'studios': sorted(studios['studio'].dropna().astype(str).unique().tolist()),
    }


def get_network_data(limit: int = 40) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sql = """
    SELECT m.title, d.director, m.main_cast, s.studio_name as production_companies, f.worldwide_revenue
    FROM mart.dim_movie m
    LEFT JOIN mart.dim_director d ON m.tmdb_id = d.tmdb_id
    LEFT JOIN mart.dim_studio s ON m.tmdb_id = s.tmdb_id
    LEFT JOIN mart.fact_box_office f ON f.tmdb_id = m.tmdb_id
    WHERE d.director IS NOT NULL
    ORDER BY f.worldwide_revenue DESC NULLS LAST
    LIMIT %s
    """
    rows = fetch_df(sql, (limit,))
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    studio_set: set[str] = set()
    movie_set: set[str] = set()
    director_set: set[str] = set()
    actor_set: set[str] = set()
    for _, row in rows.iterrows():
        movie_name = row['title'] or 'Untitled'
        if movie_name not in movie_set:
            nodes.append({'id': movie_name, 'label': movie_name, 'group': 'movie'})
            movie_set.add(movie_name)
        director = row['director']
        if director:
            director_set.add(director)
            nodes.append({'id': director, 'label': director, 'group': 'director'})
            edges.append({'source': movie_name, 'target': director, 'type': 'directed'})
        for actor in (row['main_cast'] or []):
            actor_set.add(actor)
            nodes.append({'id': actor, 'label': actor, 'group': 'actor'})
            edges.append({'source': movie_name, 'target': actor, 'type': 'acted_in'})
        studio = row['production_companies']
        if studio and studio not in studio_set:
            nodes.append({'id': studio, 'label': studio, 'group': 'studio'})
            studio_set.add(studio)
            edges.append({'source': movie_name, 'target': studio, 'type': 'produced_by'})
    return nodes, edges
