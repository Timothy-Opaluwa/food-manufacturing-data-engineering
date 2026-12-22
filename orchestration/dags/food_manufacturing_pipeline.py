from datetime import datetime, timedelta, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_ROOT = "/opt/airflow/project"

PIPELINE_PYTHON = "/home/airflow/pipeline-venv/bin/python"

DBT_EXECUTABLE = "/home/airflow/dbt-venv/bin/dbt"


default_args = {
    "owner": "food-manufacturing",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}


with DAG(
    dag_id="food_manufacturing_data_pipeline",
    description=(
        "End-to-end data engineering pipeline for "
        "food manufacturing and processing analytics"
    ),
    start_date=datetime(2026, 12, 21, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    max_active_tasks=4,
    default_args=default_args,
    tags=[
        "food-manufacturing",
        "data-engineering",
        "bigquery",
        "dbt",
    ],
) as dag:

    def python_task(task_id, script_path):

        return BashOperator(
            task_id=task_id,
            bash_command=(
                f"set -euo pipefail; "
                f"exec {PIPELINE_PYTHON} {script_path}"
            ),
            cwd=PROJECT_ROOT,
            do_xcom_push=False,
            skip_on_exit_code=None,
        )

    download_data = python_task(
        "download_and_verify_data",
        "ingestion/download_data.py",
    )

    transform_beverage = python_task(
        "transform_beverage",
        "transformation/transform_beverage.py",
    )

    transform_yeast = python_task(
        "transform_yeast",
        "transformation/transform_yeast.py",
    )

    transform_microbial = python_task(
        "transform_microbial",
        "transformation/transform_microbial.py",
    )

    transform_quality = python_task(
        "transform_product_quality",
        "transformation/transform_quality.py",
    )

    validate_silver = python_task(
        "validate_silver",
        "tests/validate_silver.py",
    )

    upload_to_gcs = python_task(
        "upload_to_gcs",
        "ingestion/upload_to_gcs.py",
    )

    load_bigquery = python_task(
        "load_bigquery",
        "warehouse/load_bigquery.py",
    )

    validate_warehouse = python_task(
        "validate_warehouse",
        "tests/validate_warehouse.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build_and_test",
        bash_command=(
            f"set -euo pipefail; "
            f"exec {DBT_EXECUTABLE} build "
            "--project-dir dbt "
            "--profiles-dir dbt"
        ),
        cwd=PROJECT_ROOT,
        do_xcom_push=False,
        skip_on_exit_code=None,
    )

    transformations = [
        transform_beverage,
        transform_yeast,
        transform_microbial,
        transform_quality,
    ]

    download_data >> transformations

    transformations >> validate_silver

    (
        validate_silver
        >> upload_to_gcs
        >> load_bigquery
        >> validate_warehouse
        >> dbt_build
    )
