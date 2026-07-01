"""verify_integration.py

Quick integration checker to validate the end-to-end CINELYTICS pipeline
from the app environment. This script performs non-destructive checks:
- Postgres connectivity
- presence of `mart` tables
- simple counts on core marts
- presence of Airflow DAG file
- presence of Streamlit Executive Insights page
- attempts a dry-run of InsightService (if available)

Run from the app venv: `python scripts/verify_integration.py`
"""
from __future__ import annotations

import importlib
import os
import sys
import traceback
from typing import List

from database.repository import PostgresRepository


def check_postgres_connection(repo: PostgresRepository) -> bool:
    try:
        repo.execute("SELECT 1")
        print("[OK] Postgres connection: reachable")
        return True
    except Exception as e:
        print("[ERROR] Postgres connection failed:", e)
        traceback.print_exc()
        return False


def check_tables(repo: PostgresRepository, tables: List[str]) -> bool:
    ok = True
    for t in tables:
        try:
            sql = f"SELECT COUNT(1) as cnt FROM {t} LIMIT 1"
            rows = repo.fetch_all(sql)
            cnt = rows[0]['cnt'] if rows else 0
            print(f"[OK] Table present: {t} (sample count: {cnt})")
        except Exception as e:
            print(f"[ERROR] Table missing or query failed: {t} -> {e}")
            ok = False
    return ok


def check_airflow_dag(dag_path: str) -> bool:
    if os.path.exists(dag_path):
        print(f"[OK] Airflow DAG found: {dag_path}")
        return True
    print(f"[WARN] Airflow DAG not found at {dag_path}")
    return False


def check_dbt_files() -> bool:
    ok = True
    profiles_path = os.path.join('dbt', 'profiles.yml')
    project_path = os.path.join('dbt', 'dbt_project.yml')

    if os.path.exists(project_path):
        print(f"[OK] DBT project config found: {project_path}")
    else:
        print(f"[ERROR] DBT project config missing: {project_path}")
        ok = False

    if os.path.exists(profiles_path):
        print(f"[OK] DBT profiles file found: {profiles_path}")
    else:
        print(f"[ERROR] DBT profiles file missing: {profiles_path}")
        ok = False

    return ok


def check_streamlit_page(page_path: str) -> bool:
    if os.path.exists(page_path):
        print(f"[OK] Streamlit page present: {page_path}")
        return True
    print(f"[ERROR] Streamlit page missing: {page_path}")
    return False


def try_insight_service_dryrun() -> bool:
    try:
        mod = importlib.import_module("analytics.services.insight_service")
        svc_cls = getattr(mod, "InsightService", None)
        if svc_cls is None:
            print("[WARN] InsightService class not found in analytics.services.insight_service")
            return False
        # InsightService requires an Engine instance; import and provide an empty engine for a dry run
        try:
            engine_mod = importlib.import_module("analytics.engine.engine")
            Engine = getattr(engine_mod, "Engine", None)
            engine = Engine([]) if Engine is not None else None
            svc = svc_cls(engine)
        except Exception:
            try:
                svc = svc_cls(None)
            except Exception as e:
                print("[WARN] Could not instantiate InsightService:", e)
                return False
        # prefer a dry_run method, else attempt run with a small timeout if available
        if hasattr(svc, "dry_run"):
            print("[OK] Found InsightService.dry_run(), executing")
            try:
                svc.dry_run()
                return True
            except Exception as e:
                print("[WARN] InsightService.dry_run() failed:", e)
                return False
        if hasattr(svc, "run"):
            print("[INFO] InsightService.run() exists — attempting a non-destructive run")
            try:
                # Some implementations accept a repository or flags; call defensively
                svc.run(dry=True)
                print("[OK] InsightService.run(dry=True) completed")
                return True
            except TypeError:
                try:
                    svc.run()
                    print("[OK] InsightService.run() completed")
                    return True
                except Exception as e:
                    print("[WARN] InsightService.run() raised an error:", e)
                    return False
        print("[WARN] InsightService found but no callable dry/run methods detected")
        return False
    except Exception as e:
        print("[ERROR] Could not import or run InsightService:", e)
        traceback.print_exc()
        return False


def main() -> int:
    repo = PostgresRepository()

    ok = True
    postgres_ok = check_postgres_connection(repo)
    ok &= postgres_ok

    mart_tables = [
        "mart.fact_box_office",
        "mart.dim_movie",
        "mart.fact_movie_genre",
        "mart.dim_studio",
        "mart.dim_director",
    ]
    ok &= check_tables(repo, mart_tables)

    airflow_dag_path = os.path.join("airflow", "dags", "cinelytics_pipeline.py")
    ok &= check_airflow_dag(airflow_dag_path)

    ok &= check_dbt_files()

    streamlit_page_path = os.path.join("streamlit_app", "pages", "executive_insights.py")
    ok &= check_streamlit_page(streamlit_page_path)

    # only attempt InsightService dry-run if Postgres is reachable
    if postgres_ok:
        ok &= try_insight_service_dryrun()
    else:
        print("[INFO] Skipping InsightService dry-run because Postgres is not reachable")

    if ok:
        print("\n[PASS] Basic integration checks passed. Proceed to full DBT + Airflow runs.")
        return 0
    print("\n[FAIL] One or more checks failed. Inspect logs above and run dbt/airflow locally.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
