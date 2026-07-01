from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

DEFAULT_ARGS = {
    'owner': 'cinelytics',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='cinelytics_dbt',
    description='Run DBT staging, intermediate, and marts for CINELYTICS',
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule_interval='30 2 * * *',
    catchup=False,
    max_active_runs=1,
    tags=['cinelytics', 'dbt'],
) as dag:

    run_staging = BashOperator(
        task_id='dbt_run_staging',
        bash_command='cd /opt/airflow/dbt && dbt run --profiles-dir . --select staging',
    )

    run_intermediate = BashOperator(
        task_id='dbt_run_intermediate',
        bash_command='cd /opt/airflow/dbt && dbt run --profiles-dir . --select intermediate',
    )

    run_marts = BashOperator(
        task_id='dbt_run_marts',
        bash_command='cd /opt/airflow/dbt && dbt run --profiles-dir . --select marts',
    )

    run_tests = BashOperator(
        task_id='dbt_test',
        bash_command='cd /opt/airflow/dbt && dbt test --profiles-dir .',
    )

    run_staging >> run_intermediate >> run_marts >> run_tests
