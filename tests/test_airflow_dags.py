from __future__ import annotations

import importlib.util
import pathlib


def test_airflow_dags_parse_without_runtime_dependencies():
    root = pathlib.Path(__file__).resolve().parents[1]
    dag_files = [root / 'airflow' / 'dags' / 'cinelytics_pipeline.py', root / 'airflow' / 'dags' / 'dbt_dag.py', root / 'airflow' / 'dags' / 'ingestion_dag.py']

    for dag_file in dag_files:
        assert dag_file.exists(), dag_file
        spec = importlib.util.spec_from_file_location(dag_file.stem, dag_file)
        assert spec is not None
        module = importlib.util.module_from_spec(spec)
        assert module is not None
