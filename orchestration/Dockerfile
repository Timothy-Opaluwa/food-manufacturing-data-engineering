FROM apache/airflow:3.1.0-python3.12

USER airflow

COPY requirements-pipeline.txt /tmp/requirements-pipeline.txt
COPY requirements-dbt.txt /tmp/requirements-dbt.txt

RUN python -m venv /home/airflow/pipeline-venv \
    && /home/airflow/pipeline-venv/bin/python -m pip install --no-cache-dir -r /tmp/requirements-pipeline.txt \
    && /home/airflow/pipeline-venv/bin/python -m pip check

RUN python -m venv /home/airflow/dbt-venv \
    && /home/airflow/dbt-venv/bin/python -m pip install --no-cache-dir -r /tmp/requirements-dbt.txt \
    && /home/airflow/dbt-venv/bin/python -m pip check
