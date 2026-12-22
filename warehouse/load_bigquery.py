import json
import logging

from pathlib import Path

import pyarrow.parquet as pq

from google.cloud import bigquery


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = (
    PROJECT_ROOT
    / "config"
    / "cloud_settings.json"
)

PROCESSED_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def load_config():

    with CONFIG_PATH.open(
        "r",
        encoding="utf-8-sig",
    ) as file:

        return json.load(file)


def load_table(client, source_uri, table_id, location):

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=(
            bigquery.WriteDisposition.WRITE_TRUNCATE
        ),
        create_disposition=(
            bigquery.CreateDisposition.CREATE_IF_NEEDED
        ),
    )

    logger.info("Loading table: %s", table_id)

    job = client.load_table_from_uri(
        source_uri,
        table_id,
        job_config=job_config,
        location=location,
    )

    job.result()

    table = client.get_table(table_id)

    logger.info(
        "Loaded %s records into %s",
        f"{table.num_rows:,}",
        table.table_id,
    )

    return table


def run_loading():

    config = load_config()

    project_id = config["project_id"]
    location = config["location"]

    bucket_name = config["gcs"]["bucket_name"]
    silver_prefix = config["gcs"]["silver_prefix"]

    dataset_id = config["bigquery"]["silver_dataset"]

    client = bigquery.Client(
        project=project_id,
        location=location,
    )

    dataset = client.get_dataset(
        f"{project_id}.{dataset_id}"
    )

    if dataset.location.lower() != location.lower():
        raise ValueError("BigQuery dataset location mismatch")

    parquet_files = sorted(
        PROCESSED_DIR.rglob("*.parquet")
    )

    if len(parquet_files) != 10:
        raise ValueError(
            "Expected 10 validated Silver Parquet files"
        )

    total_expected_rows = 0
    total_loaded_rows = 0

    logger.info("Starting BigQuery Silver loading")

    for file_path in parquet_files:

        relative_path = file_path.relative_to(
            PROCESSED_DIR
        ).as_posix()

        source_uri = (
            f"gs://{bucket_name}/"
            f"{silver_prefix}/{relative_path}"
        )

        table_name = file_path.stem

        table_id = (
            f"{project_id}.{dataset_id}.{table_name}"
        )

        parquet = pq.ParquetFile(file_path)

        expected_rows = parquet.metadata.num_rows

        table = load_table(
            client,
            source_uri,
            table_id,
            location,
        )

        if table.num_rows != expected_rows:
            raise ValueError(
                f"Row count mismatch: {table_name}"
            )

        expected_columns = set(
            parquet.schema_arrow.names
        )

        actual_columns = {
            field.name
            for field in table.schema
        }

        if expected_columns != actual_columns:
            raise ValueError(
                f"Schema column mismatch: {table_name}"
            )

        total_expected_rows += expected_rows
        total_loaded_rows += table.num_rows

        print(f"\nTable: {table_name}")
        print(f"Expected rows: {expected_rows:,}")
        print(f"BigQuery rows: {table.num_rows:,}")
        print(f"Columns: {len(table.schema)}")
        print("Row count: PASSED")
        print("Schema columns: PASSED")
        print("-" * 70)

    print("\nBIGQUERY LOADING SUMMARY")
    print("=" * 70)

    print(f"Project: {project_id}")
    print(f"Dataset: {dataset_id}")
    print(f"Location: {location}")
    print(f"Tables loaded: {len(parquet_files)}")
    print(f"Expected rows: {total_expected_rows:,}")
    print(f"Loaded rows: {total_loaded_rows:,}")

    if total_expected_rows != total_loaded_rows:
        raise ValueError("Final row reconciliation failed")

    print("Record reconciliation: PASSED")
    print("BIGQUERY LOADING: PASSED")


if __name__ == "__main__":
    run_loading()