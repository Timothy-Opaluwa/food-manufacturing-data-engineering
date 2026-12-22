from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "product_quality"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "product_quality"
)


WORKBOOKS = {
    "Anthocyanins_Data.xlsx": ("anthocyanins", 3),
    "Aroma_Data.xlsx": ("aroma", 3),
    "Color_Data.xlsx": ("colour", 1),
    "Enzymes_Data.xlsx": ("enzymes", 1),
    "Polyphenols_Data.xlsx": ("polyphenols", 3),
    "Vitamins_Data.xlsx": ("vitamins", 2),
}


METHOD_MAPPING = {
    "HP": "HPP",
    "HPP": "HPP",
    "PF": "PEF",
    "PEF": "PEF",
    "OH": "Ohmic",
    "TT": "Thermal",
}


TREATMENT_MAPPING = {
    "hpp": "HPP",
    "hp": "HPP",
    "pef": "PEF",
    "pf": "PEF",
    "oh": "Ohmic",
    "ohmic": "Ohmic",
    "thermal": "Thermal",
    "tt": "Thermal",
    "untreated": "Untreated",
}


def prepare_metadata(body, filename, category):

    metadata = body.iloc[:, :3].copy()

    metadata.columns = [
        "source_sample_code",
        "source_treatment",
        "storage_days",
    ]

    metadata["source_sample_code"] = (
        metadata["source_sample_code"]
        .astype("string")
        .str.strip()
    )

    metadata["source_treatment"] = (
        metadata["source_treatment"]
        .astype("string")
        .str.strip()
    )

    metadata["storage_days"] = pd.to_numeric(
        metadata["storage_days"],
        errors="raise",
    ).astype("Int64")

    code_parts = metadata["source_sample_code"].str.extract(
        r"^(HP|HPP|PF|PEF|OH|TT)-([ud])(\d+)$"
    )

    if code_parts.isna().any().any():
        raise ValueError(
            f"Unexpected sample code: {filename}"
        )

    metadata["processing_method_from_code"] = (
        code_parts[0].map(METHOD_MAPPING)
    )

    metadata["sample_stage"] = code_parts[1].map(
        {
            "u": "untreated",
            "d": "treated",
        }
    )

    metadata["storage_days_from_code"] = pd.to_numeric(
        code_parts[2],
        errors="raise",
    ).astype("Int64")

    metadata["storage_day_mismatch"] = (
        metadata["storage_days"]
        != metadata["storage_days_from_code"]
    )

    metadata["standardised_sample_code"] = (
        metadata["processing_method_from_code"]
        + "-"
        + code_parts[1]
        + code_parts[2]
    )

    normalised_treatment = (
        metadata["source_treatment"]
        .str.lower()
        .map(TREATMENT_MAPPING)
    )

    metadata["treatment_label_conflict"] = (
        (
            normalised_treatment
            != metadata["processing_method_from_code"]
        )
        & ~(
            (metadata["sample_stage"] == "untreated")
            & (normalised_treatment == "Untreated")
        )
    ) | normalised_treatment.isna()

    metadata["quality_category"] = category
    metadata["source_file"] = filename
    metadata["source_sheet"] = "Raw Data"
    metadata["source_row_number"] = metadata.index + 1

    metadata["observation_id"] = (
        category
        + "_row_"
        + metadata["source_row_number"].astype(str)
    )

    return metadata


def transform_workbook(filename, category, header_count):

    raw = pd.read_excel(
        SOURCE_DIR / filename,
        sheet_name="Raw Data",
        header=None,
    )

    body = raw.iloc[header_count:].dropna(
        how="all"
    ).copy()

    metadata = prepare_metadata(
        body,
        filename,
        category,
    )

    name_row = 1 if header_count == 3 else 0

    measurement_tables = []

    for column_position in range(3, raw.shape[1]):

        measurement = metadata.copy()

        measurement_name = str(
            raw.iloc[name_row, column_position]
        ).strip()

        measurement["measurement_name"] = measurement_name

        measurement["source_column_number"] = (
            column_position + 1
        )

        measurement["measurement_id"] = (
            f"{category}_col_{column_position + 1}"
        )

        if header_count >= 2:

            unit = raw.iloc[
                header_count - 1,
                column_position,
            ]

            measurement["measurement_unit"] = (
                str(unit).strip()
                if pd.notna(unit)
                else None
            )

        else:

            # No explicit unit row in the workbook.
            measurement["measurement_unit"] = None

        measurement["measurement_value"] = pd.to_numeric(
            body.iloc[:, column_position],
            errors="raise",
        ).astype("float64")

        measurement_tables.append(measurement)

    result = pd.concat(
        measurement_tables,
        ignore_index=True,
    )

    expected_measurements = (
        len(body) * (raw.shape[1] - 3)
    )

    if len(result) != expected_measurements:
        raise ValueError(
            f"Measurement reconciliation failed: {filename}"
        )

    print(f"\nWorkbook: {filename}")
    print(f"Source observations: {len(body)}")
    print(f"Output measurements: {len(result):,}")

    return result, len(body), expected_measurements


def run_transformation():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tables = []

    total_source_observations = 0
    total_expected_measurements = 0

    print("\nPRODUCT QUALITY TRANSFORMATION")
    print("=" * 70)

    for filename, settings in WORKBOOKS.items():

        category, header_count = settings

        df, source_observations, expected_measurements = (
            transform_workbook(
                filename,
                category,
                header_count,
            )
        )

        tables.append(df)

        total_source_observations += source_observations

        total_expected_measurements += expected_measurements

    quality = pd.concat(
        tables,
        ignore_index=True,
    )

    quality["measurement_unit"] = (
        quality["measurement_unit"].astype("string")
    )

    duplicate_keys = quality.duplicated(
        subset=[
            "observation_id",
            "measurement_id",
        ]
    ).sum()

    if duplicate_keys:
        raise ValueError("Duplicate quality measurement keys")

    if len(quality) != total_expected_measurements:
        raise ValueError("Measurement count mismatch")

    destination = (
        OUTPUT_DIR / "product_quality_measurements.parquet"
    )

    quality.to_parquet(
        destination,
        engine="pyarrow",
        compression="snappy",
        index=False,
    )

    saved_rows = pq.ParquetFile(
        destination
    ).metadata.num_rows

    if saved_rows != total_expected_measurements:
        raise ValueError("Parquet record reconciliation failed")

    print("\nDATA QUALITY SUMMARY")
    print("=" * 70)

    print(
        "Treatment label conflicts at measurement level:",
        quality["treatment_label_conflict"].sum(),
    )

    print(
        "Observations with treatment label conflicts:",
        quality.loc[
            quality["treatment_label_conflict"],
            "observation_id",
        ].nunique(),
    )

    print(
        "Storage day mismatches:",
        quality["storage_day_mismatch"].sum(),
    )

    print(
        "Missing measurement values:",
        quality["measurement_value"].isna().sum(),
    )

    print(f"Duplicate measurement keys: {duplicate_keys}")

    print("\nRECORD RECONCILIATION")
    print("=" * 70)

    print(
        f"Source observations: {total_source_observations:,}"
    )

    print(
        f"Expected measurements: {total_expected_measurements:,}"
    )

    print(f"Output measurements: {saved_rows:,}")

    print(
        "Unique measurement identifiers:",
        quality["measurement_id"].nunique(),
    )

    print(f"Columns: {len(quality.columns)}")
    print(f"Saved: {destination.name}")

    print("Record reconciliation: PASSED")
    print("Transformation completed successfully")


if __name__ == "__main__":
    run_transformation()