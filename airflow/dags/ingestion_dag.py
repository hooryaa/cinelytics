from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

DEFAULT_ARGS = {
    'owner': 'cinelytics',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='cinelytics_ingestion',
    description='Ingest TMDB and OMDB data into PostgreSQL and trigger DBT transformations',
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule_interval='0 2 * * *',
    catchup=False,
    max_active_runs=1,
    tags=['cinelytics', 'ingestion'],
) as dag:

    def check_api_keys():
        import os
        if not os.getenv('TMDB_API_KEY') or not os.getenv('OMDB_API_KEY'):
            raise ValueError('TMDB_API_KEY and OMDB_API_KEY must be set')

    def placeholder_ingest():
        print('Placeholder ingestion task. Replace with real TMDB/OMDB ingestion logic.')

    check_api = PythonOperator(
        task_id='check_api_keys',
        python_callable=check_api_keys,
    )

    ingest = PythonOperator(
        task_id='ingest_placeholder',
        python_callable=placeholder_ingest,
    )

    check_api >> ingest
