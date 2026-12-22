from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "beverage_bottling"
    / "production_raw.xlsx"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "beverage_bottling"
)

HOUR_KEYS = ["date", "hour_start", "hour_end"]

TOLERANCE = 0.000001


def prepare_table(df, sheet_name):
    df = df.copy()

    df["date"] = pd.to_datetime(df["date"]).dt.date

    df["source_file"] = SOURCE_FILE.name
    df["source_sheet"] = sheet_name
    df["source_row_number"] = range(2, len(df) + 2)

    return df


def duration_to_seconds(value):
    return (
        value.hour * 3600
        + value.minute * 60
        + value.second
        + value.microsecond / 1_000_000
    )


def transform_hourly_production(df, operations):

    df = prepare_table(df, "processed_hourly")

    operation_keys = pd.MultiIndex.from_frame(
        operations[HOUR_KEYS]
    )

    production_keys = pd.MultiIndex.from_frame(
        df[HOUR_KEYS]
    )

    df["has_matching_operation"] = production_keys.isin(
        operation_keys
    )

    return df


def transform_daily_operations(df):

    df = prepare_table(df, "daily_operation_summary")

    df["expected_liters"] = (
        df["production_units"] * df["product_type_l"]
    )

    df["volume_mismatch"] = (
        df["liters_produced"] != df["expected_liters"]
    )

    df["time_balance_difference_h"] = (
        df["monitored_time_dec"]
        - df["operation_time_dec"]
        - df["pause_time_dec"]
    )

    df["time_balance_mismatch"] = (
        df["time_balance_difference_h"].abs() > TOLERANCE
    )

    return df


def transform_hourly_operations(df, production):

    df = prepare_table(df, "hourly_operation_breakdown")

    df["has_shared_hour_key"] = df.duplicated(
        subset=HOUR_KEYS,
        keep=False,
    )

    df["time_balance_difference_h"] = (
        df["monitored_time_h"]
        - df["operation_time_h"]
        - df["downtime_h"]
    )

    df["time_balance_mismatch"] = (
        df["time_balance_difference_h"].abs() > TOLERANCE
    )

    production_keys = pd.MultiIndex.from_frame(
        production[HOUR_KEYS]
    )

    operation_keys = pd.MultiIndex.from_frame(
        df[HOUR_KEYS]
    )

    df["has_matching_production"] = operation_keys.isin(
        production_keys
    )

    return df


def transform_downtime_events(df, production):

    df = prepare_table(df, "downtime_event_log")

    df["downtime_seconds"] = df["downtime_time"].map(
        duration_to_seconds
    )

    # Preserve the original duration representation.
    df["downtime_time"] = df["downtime_time"].map(
        lambda value: value.isoformat()
    )

    production_start = production["date"].min()
    production_end = production["date"].max()

    df["outside_production_date_range"] = (
        (df["date"] < production_start)
        | (df["date"] > production_end)
    )

    return df


def save_parquet(df, table_name):

    destination = OUTPUT_DIR / f"{table_name}.parquet"

    df.to_parquet(
        destination,
        engine="pyarrow",
        compression="snappy",
        index=False,
    )

    saved_rows = pq.ParquetFile(
        destination
    ).metadata.num_rows

    if saved_rows != len(df):
        raise ValueError(
            f"Record count mismatch: {table_name}"
        )

    print(f"Saved: {destination.name}")
    print(f"Records: {saved_rows:,}")
    print(f"Columns: {len(df.columns)}")
    print("-" * 70)

    return saved_rows


def run_transformation():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    sheets = pd.read_excel(
        SOURCE_FILE,
        sheet_name=None,
    )

    raw_hourly = sheets["processed_hourly"].copy()
    raw_operations = sheets["hourly_operation_breakdown"].copy()

    raw_hourly["date"] = pd.to_datetime(
        raw_hourly["date"]
    ).dt.date

    raw_operations["date"] = pd.to_datetime(
        raw_operations["date"]
    ).dt.date

    production = transform_hourly_production(
        raw_hourly,
        raw_operations,
    )

    daily = transform_daily_operations(
        sheets["daily_operation_summary"]
    )

    operations = transform_hourly_operations(
        raw_operations,
        production,
    )

    downtime = transform_downtime_events(
        sheets["downtime_event_log"],
        production,
    )

    tables = {
        "beverage_hourly_production": production,
        "beverage_daily_operations": daily,
        "beverage_hourly_operations": operations,
        "beverage_downtime_events": downtime,
    }

    print("\nBEVERAGE BOTTLING TRANSFORMATION")
    print("=" * 70)

    total_source_rows = sum(
        len(df) for df in sheets.values()
    )

    total_output_rows = 0

    for table_name, df in tables.items():
        total_output_rows += save_parquet(df, table_name)

    print("\nDATA QUALITY SUMMARY")
    print("=" * 70)

    print(
        "Production volume mismatches:",
        daily["volume_mismatch"].sum(),
    )

    print(
        "Daily time balance mismatches:",
        daily["time_balance_mismatch"].sum(),
    )

    print(
        "Hourly time balance mismatches:",
        operations["time_balance_mismatch"].sum(),
    )

    print(
        "Rows sharing hourly operation keys:",
        operations["has_shared_hour_key"].sum(),
    )

    print(
        "Production rows without matching operations:",
        (~production["has_matching_operation"]).sum(),
    )

    print(
        "Operation rows without matching production:",
        (~operations["has_matching_production"]).sum(),
    )

    print(
        "Downtime events outside production date range:",
        downtime["outside_production_date_range"].sum(),
    )

    print("\nRECORD RECONCILIATION")
    print("=" * 70)

    print(f"Source records: {total_source_rows:,}")
    print(f"Output records: {total_output_rows:,}")

    if total_source_rows != total_output_rows:
        raise ValueError("Source and output record counts differ")

    print("Record reconciliation: PASSED")
    print("Transformation completed successfully")


if __name__ == "__main__":
    run_transformation()