import json

from pathlib import Path

import pyarrow as pa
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


def expected_bigquery_type(arrow_type):

    if pa.types.is_boolean(arrow_type):
        return "BOOLEAN"

    if pa.types.is_integer(arrow_type):
        return "INTEGER"

    if pa.types.is_floating(arrow_type):
        return "FLOAT"

    if (
        pa.types.is_string(arrow_type)
        or pa.types.is_large_string(arrow_type)
    ):
        return "STRING"

    if pa.types.is_date(arrow_type):
        return "DATE"

    if pa.types.is_time(arrow_type):
        return "TIME"

    raise ValueError(
        f"Unsupported Arrow type: {arrow_type}"
    )


def normalise_bigquery_type(field_type):

    aliases = {
        "INT64": "INTEGER",
        "FLOAT64": "FLOAT",
        "BOOL": "BOOLEAN",
    }

    return aliases.get(field_type, field_type)


def run_validation():

    with CONFIG_PATH.open(
        "r",
        encoding="utf-8-sig",
    ) as file:

        config = json.load(file)

    project_id = config["project_id"]
    location = config["location"]
    dataset_name = config["bigquery"]["silver_dataset"]

    dataset_id = f"{project_id}.{dataset_name}"

    client = bigquery.Client(
        project=project_id,
        location=location,
    )

    parquet_files = sorted(
        PROCESSED_DIR.rglob("*.parquet")
    )

    expected_tables = {
        file.stem for file in parquet_files
    }

    actual_tables = {
        table.table_id
        for table in client.list_tables(dataset_id)
    }

    if expected_tables != actual_tables:
        raise ValueError(
            f"Missing tables: {expected_tables - actual_tables}; "
            f"Unexpected tables: {actual_tables - expected_tables}"
        )

    total_rows = 0
    total_columns = 0

    print("\nCLOUD WAREHOUSE VALIDATION")
    print("=" * 70)

    for file_path in parquet_files:

        parquet = pq.ParquetFile(file_path)

        table = client.get_table(
            f"{dataset_id}.{file_path.stem}"
        )

        expected_rows = parquet.metadata.num_rows

        if expected_rows != table.num_rows:
            raise ValueError(
                f"Row count mismatch: {table.table_id}"
            )

        expected_schema = {
            field.name: expected_bigquery_type(field.type)
            for field in parquet.schema_arrow
        }

        actual_schema = {
            field.name: normalise_bigquery_type(
                field.field_type
            )
            for field in table.schema
        }

        if expected_schema != actual_schema:

            print(f"\nSchema mismatch: {table.table_id}")

            for name in sorted(
                set(expected_schema) | set(actual_schema)
            ):

                expected = expected_schema.get(name)
                actual = actual_schema.get(name)

                if expected != actual:
                    print(
                        f"{name}: expected={expected}, "
                        f"actual={actual}"
                    )

            raise ValueError("Warehouse schema validation failed")

        total_rows += table.num_rows
        total_columns += len(table.schema)

        print(f"\nTable: {table.table_id}")
        print(f"Records: {table.num_rows:,}")
        print(f"Columns: {len(table.schema)}")
        print("Row count: PASSED")
        print("Data types: PASSED")

    print("\nVALIDATION SUMMARY")
    print("=" * 70)

    print(f"Validated tables: {len(actual_tables)}")
    print(f"Validated records: {total_rows:,}")
    print(f"Validated columns: {total_columns}")
    print("Table inventory: PASSED")
    print("Record reconciliation: PASSED")
    print("Schema data type validation: PASSED")
    print("CLOUD WAREHOUSE VALIDATION: PASSED")


if __name__ == "__main__":
    run_validation()