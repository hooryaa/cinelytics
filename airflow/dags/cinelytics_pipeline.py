import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator


DEFAULT_ARGS = {
    'owner': 'cinelytics',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


with DAG(
    dag_id='cinelytics_pipeline',
    description='Production pipeline: ingestion -> transformations -> quality -> insights',
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule_interval='0 3 * * *',
    catchup=False,
    max_active_runs=1,
    tags=['cinelytics', 'pipeline'],
) as dag:

    def run_ingestion(**context):
        from ingestion.pipeline.manager import PipelineManager
        from ingestion.extractors.tmdb_extractor import TMDBExtractor
        from ingestion.loaders.postgres_loader import PostgresLoader

        manager = PipelineManager()
        extractor = TMDBExtractor()
        loader = PostgresLoader()
        result = manager.run(extractor, loader)
        # push load metrics for downstream tasks
        context['ti'].xcom_push(key='ingestion_result', value={
            'inserted': result.inserted_rows,
            'updated': result.updated_rows,
            'rejected': result.rejected_rows,
            'run_id': result.run_id,
        })

    ingestion = PythonOperator(
        task_id='tmdb_ingestion',
        python_callable=run_ingestion,
        provide_context=True,
    )

    dbt_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, 'dbt'))
    dbt_run = BashOperator(
        task_id='dbt_run_all',
        bash_command=f'cd {dbt_dir} && dbt deps && dbt run --profiles-dir . && dbt test --profiles-dir .',
    )

    def data_quality_checks():
        from database.repository import PostgresRepository
        repo = PostgresRepository()
        # basic checks: non-empty gold tables
        rows = repo.fetch_all('SELECT COUNT(*) as cnt FROM mart.fact_box_office')
        cnt = rows[0]['cnt'] if rows else 0
        if cnt == 0:
            raise ValueError('No rows in mart.fact_box_office after dbt run')

    quality = PythonOperator(
        task_id='data_quality_checks',
        python_callable=data_quality_checks,
    )

    def run_insight_engine(**context):
        from database.repository import PostgresRepository
        from analytics.engine.engine import Engine
        from analytics.services.insight_service import InsightService
        from analytics.analyzers.revenue import RevenueAnalyzer
        from analytics.analyzers.correlations import CorrelationAnalyzer
        from analytics.analyzers.anomalies import AnomalyAnalyzer
        from analytics.analyzers.quality import DataQualityAnalyzer
        from analytics.analyzers.trends import TrendAnalyzer
        from analytics.analyzers.ratings import RatingsAnalyzer
        from analytics.analyzers.genres import GenresAnalyzer
        from analytics.analyzers.studios import StudiosAnalyzer
        from analytics.analyzers.directors import DirectorsAnalyzer

        repo = PostgresRepository()
        analyzers = [
            DataQualityAnalyzer(),
            RevenueAnalyzer(),
            StudiosAnalyzer(),
            DirectorsAnalyzer(),
            GenresAnalyzer(),
            RatingsAnalyzer(),
            TrendAnalyzer(),
            CorrelationAnalyzer(),
            AnomalyAnalyzer(),
        ]
        engine = Engine(analyzers)
        service = InsightService(engine)
        service.run(repo)

    insights = PythonOperator(
        task_id='run_insight_engine',
        python_callable=run_insight_engine,
        provide_context=True,
    )

    # Orchestration
    ingestion >> dbt_run >> quality >> insights
