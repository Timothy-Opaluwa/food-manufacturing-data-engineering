from pathlib import Path

import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "processed"


EXPECTED_TABLES = {
    "beverage_bottling/beverage_hourly_production.parquet": 272,
    "beverage_bottling/beverage_daily_operations.parquet": 59,
    "beverage_bottling/beverage_hourly_operations.parquet": 265,
    "beverage_bottling/beverage_downtime_events.parquet": 1388,
    "yeast_cultivation/yeast_inline_monitoring.parquet": 443707,
    "yeast_cultivation/yeast_offline_measurements.parquet": 535,
    "microbial_kinetics/microbial_hpp_measurements.parquet": 41,
    "microbial_kinetics/microbial_hpp_summary.parquet": 14,
    "microbial_kinetics/microbial_pef_measurements.parquet": 36,
    "product_quality/product_quality_measurements.parquet": 4666,
}


ANALYTICAL_KEYS = {
    "beverage_hourly_production": [
        "date", "hour_start", "hour_end"
    ],
    "beverage_daily_operations": [
        "date", "product_type_l"
    ],
    "beverage_downtime_events": [
        "downtime_id"
    ],
    "yeast_inline_monitoring": [
        "experiment_id", "elapsed_time_h"
    ],
    "yeast_offline_measurements": [
        "experiment_id", "elapsed_time_h"
    ],
    "product_quality_measurements": [
        "observation_id", "measurement_id"
    ],
}


def validate_key(df, columns, table_name):

    if df[columns].isna().any().any():
        raise ValueError(
            f"Missing key values: {table_name}"
        )

    if df.duplicated(subset=columns).any():
        raise ValueError(
            f"Duplicate keys: {table_name}, {columns}"
        )


def validate_table(relative_path, expected_rows):

    file_path = DATA_DIR / relative_path

    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    parquet = pq.ParquetFile(file_path)

    actual_rows = parquet.metadata.num_rows

    if actual_rows != expected_rows:
        raise ValueError(
            f"Record count mismatch: {file_path.name}. "
            f"Expected {expected_rows}, found {actual_rows}"
        )

    available_columns = parquet.schema_arrow.names

    lineage_columns = [
        "source_file",
        "source_row_number",
    ]

    if "source_sheet" in available_columns:
        lineage_columns.append("source_sheet")

    if file_path.stem == "product_quality_measurements":
        lineage_columns.append("source_column_number")

    analytical_columns = ANALYTICAL_KEYS.get(
        file_path.stem,
        [],
    )

    required_columns = list(
        dict.fromkeys(
            lineage_columns + analytical_columns
        )
    )

    df = parquet.read(
        columns=required_columns
    ).to_pandas()

    validate_key(
        df,
        lineage_columns,
        file_path.stem,
    )

    if analytical_columns:
        validate_key(
            df,
            analytical_columns,
            file_path.stem,
        )

    print(f"\nTable: {file_path.stem}")
    print(f"Expected rows: {expected_rows:,}")
    print(f"Actual rows: {actual_rows:,}")
    print("Record count: PASSED")
    print("Source lineage: PASSED")

    if analytical_columns:
        print("Analytical key validation: PASSED")

    return actual_rows


def run_validation():

    print("\nSILVER LAYER VALIDATION")
    print("=" * 70)

    actual_files = {
        file.relative_to(DATA_DIR).as_posix()
        for file in DATA_DIR.rglob("*.parquet")
    }

    expected_files = set(EXPECTED_TABLES)

    missing_files = expected_files - actual_files
    unexpected_files = actual_files - expected_files

    if missing_files or unexpected_files:
        raise ValueError(
            f"Missing files: {missing_files}; "
            f"Unexpected files: {unexpected_files}"
        )

    total_rows = 0

    for relative_path, expected_rows in EXPECTED_TABLES.items():

        total_rows += validate_table(
            relative_path,
            expected_rows,
        )

    print("\nVALIDATION SUMMARY")
    print("=" * 70)

    print(f"Expected tables: {len(EXPECTED_TABLES)}")
    print(f"Validated tables: {len(actual_files)}")
    print(f"Total validated rows: {total_rows:,}")
    print("File inventory: PASSED")
    print("Record reconciliation: PASSED")
    print("Source lineage validation: PASSED")
    print("Selected analytical keys: PASSED")
    print("SILVER LAYER VALIDATION: PASSED")


if __name__ == "__main__":
    run_validation()