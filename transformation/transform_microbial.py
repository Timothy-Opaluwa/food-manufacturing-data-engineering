from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "microbial_kinetics"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "microbial_kinetics"
)

HPP_FILE = (
    "HPP_MicrobialCount_Cherry_Raspberry_Juice.xlsx"
)

PEF_FILE = (
    "PEF_MicrobialCount_Cherry_Raspberry_Juice.xlsx"
)


HPP_COLUMNS = {
    "juice": "juice_type",
    "treatment": "treatment",
    "pressure.MPa": "pressure_mpa",
    "time.min": "treatment_duration_min",
    "code": "sample_code",
    "repetition": "replicate",
    "log.count": "log_count",
}


HPP_SUMMARY_COLUMNS = {
    "code": "sample_code",
    "treatment": "treatment_description",
    "log.red": "log_reduction",
    "st.dev": "standard_deviation",
}


PEF_COLUMNS = {
    "juice": "juice_type",
    "treatment": "treatment",
    "E.kVpercm": "electric_field_kv_per_cm",
    "specific.energy.kJ/L": "specific_energy_kj_per_l",
    "code": "sample_code",
    "replicate": "replicate",
    "log dilution": "log_dilution",
    "dilution.factor": "dilution_factor",
    "diluted.count": "diluted_count",
    "total.count": "total_count",
    "log.reduction": "log_reduction",
    "negative.log.reduc": "negative_log_reduction",
    "log.count": "log_count",
}


def read_source(filename, sheet_name, column_mapping):

    df = pd.read_excel(
        SOURCE_DIR / filename,
        sheet_name=sheet_name,
    )

    source_rows = len(df)

    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    if set(df.columns) != set(column_mapping):
        raise ValueError(
            f"Unexpected schema: {filename} / {sheet_name}"
        )

    # Remove fully empty worksheet separator rows only.
    df = df.dropna(how="all").copy()

    blank_rows_removed = source_rows - len(df)

    df = df.rename(columns=column_mapping)

    df["source_file"] = filename
    df["source_sheet"] = sheet_name
    df["source_row_number"] = df.index + 2

    return df, source_rows, blank_rows_removed


def convert_numeric(df, columns):

    for column in columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        )

    return df


def normalise_measurements(df):

    df["juice_type"] = (
        df["juice_type"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["treatment"] = (
        df["treatment"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["sample_code"] = (
        df["sample_code"]
        .astype("string")
        .str.strip()
    )

    df["replicate"] = pd.to_numeric(
        df["replicate"],
        errors="raise",
    ).astype("Int64")

    df["has_shared_sample_key"] = df.duplicated(
        subset=[
            "juice_type",
            "sample_code",
            "replicate",
        ],
        keep=False,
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

    print(f"\nSaved: {destination.name}")
    print(f"Records: {saved_rows:,}")
    print(f"Columns: {len(df.columns)}")

    return saved_rows


def run_transformation():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    hpp, hpp_source, hpp_blank = read_source(
        HPP_FILE,
        "Sheet1",
        HPP_COLUMNS,
    )

    hpp_summary, summary_source, summary_blank = read_source(
        HPP_FILE,
        "Sheet2",
        HPP_SUMMARY_COLUMNS,
    )

    pef, pef_source, pef_blank = read_source(
        PEF_FILE,
        "Sheet1",
        PEF_COLUMNS,
    )

    hpp = normalise_measurements(hpp)

    hpp = convert_numeric(
        hpp,
        [
            "pressure_mpa",
            "treatment_duration_min",
            "log_count",
        ],
    )

    hpp_summary = convert_numeric(
        hpp_summary,
        [
            "log_reduction",
            "standard_deviation",
        ],
    )

    hpp_summary["sample_code"] = (
        hpp_summary["sample_code"]
        .astype("string")
        .str.strip()
    )

    hpp_summary["has_matching_sample"] = (
        hpp_summary["sample_code"].isin(
            hpp["sample_code"]
        )
    )

    pef = normalise_measurements(pef)

    pef = convert_numeric(
        pef,
        [
            "electric_field_kv_per_cm",
            "specific_energy_kj_per_l",
            "log_dilution",
            "dilution_factor",
            "diluted_count",
            "total_count",
            "log_reduction",
            "negative_log_reduction",
            "log_count",
        ],
    )

    print("\nMICROBIAL KINETICS TRANSFORMATION")
    print("=" * 70)

    output_rows = (
        save_parquet(hpp, "microbial_hpp_measurements")
        + save_parquet(hpp_summary, "microbial_hpp_summary")
        + save_parquet(pef, "microbial_pef_measurements")
    )

    total_source_rows = (
        hpp_source + summary_source + pef_source
    )

    total_blank_rows = (
        hpp_blank + summary_blank + pef_blank
    )

    print("\nDATA QUALITY SUMMARY")
    print("=" * 70)

    print(
        "HPP rows sharing sample keys:",
        hpp["has_shared_sample_key"].sum(),
    )

    print(
        "PEF rows sharing sample keys:",
        pef["has_shared_sample_key"].sum(),
    )

    print(
        "HPP summaries without matching samples:",
        (~hpp_summary["has_matching_sample"]).sum(),
    )

    print("\nRECORD RECONCILIATION")
    print("=" * 70)

    print(f"Source rows excluding headers: {total_source_rows}")
    print(f"Fully empty rows removed: {total_blank_rows}")
    print(f"Output records: {output_rows}")

    if total_source_rows != output_rows + total_blank_rows:
        raise ValueError("Record reconciliation failed")

    print("Record reconciliation: PASSED")
    print("Transformation completed successfully")


if __name__ == "__main__":
    run_transformation()