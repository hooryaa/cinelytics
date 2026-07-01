from __future__ import annotations

import logging
from typing import Iterable

from airflow import DAG
from airflow.operators.python import PythonOperator

from config.logging import configure_logging

logger = logging.getLogger(__name__)


class OrchestrationManager:
    """Build and deploy orchestration DAGs for CINELYTICS."""

    def __init__(self, default_args: dict | None = None):
        configure_logging()
        self.default_args = default_args or {
            'owner': 'cinelytics',
            'depends_on_past': False,
            'retries': 1,
        }

    def create_dag(self, dag_id: str, schedule_interval: str | None, tasks: Iterable[PythonOperator]) -> DAG:
        logger.info('Creating DAG %s', dag_id)
        dag = DAG(dag_id=dag_id, default_args=self.default_args, schedule_interval=schedule_interval)
        for task in tasks:
            task.dag = dag
        return dag
