from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "yeast_cultivation"
    / "extracted"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "yeast_cultivation"
)


INLINE_COLUMNS = {
    "Time (h)": "elapsed_time_h",
    "Dissolved CO2 (%-sat)": "dissolved_co2_pct_sat",
    "Transmission (arb. Unit)": "transmission_au",
    "Reflection (arb. Unit)": "reflection_au",
    "Conductivity (mS/cm)": "conductivity_ms_per_cm",
    "Permittivity (pF/cm)": "permittivity_pf_per_cm",
    "fc (kHz)": "fc_khz",
    "DeltaEps (pF/cm)": "delta_eps_pf_per_cm",
    "Alpha": "alpha",
    "Fitting Quality (Cole fit R2)": "cole_fit_r2",
    "Fitting Error (Cole fit RMSE)": "cole_fit_rmse",
    "pH": "ph",
    "Dissolved O2 (% air sat)": "dissolved_o2_pct_air_sat",
    "Temperature (°C)": "temperature_c",
    "Agitation rate (rpm)": "agitation_rate_rpm",
}

FREQUENCIES = [
    300, 374, 466, 580,
    720, 896, 1118, 1392,
    1729, 2155, 2689, 3347,
    4158, 5188, 6447, 8030, 9995,
]

for frequency in FREQUENCIES:
    INLINE_COLUMNS[f"C ({frequency}kHz)"] = (
        f"c_{frequency}_khz"
    )


OFFLINE_COLUMNS = {
    "Time (h)": "elapsed_time_h",
    "VCD Mean (cells/mL)": "vcd_mean_cells_per_ml",
    "VCD SEM (cells/mL)": "vcd_sem_cells_per_ml",
    "TCD Mean (cells/mL)": "tcd_mean_cells_per_ml",
    "TCD SEM (cells/mL)": "tcd_sem_cells_per_ml",
    "Viability Mean (%)": "viability_mean_pct",
    "Viability SEM (%)": "viability_sem_pct",
    "Avg. diameter Mean (µm)": "avg_diameter_mean_um",
    "Avg. diameter SEM (µm)": "avg_diameter_sem_um",
    "Density (g/cm³)": "density_g_per_cm3",
    "Refractive index": "refractive_index",
    "Original gravity (SG)": "original_gravity_sg",
    "Real extract (SG)": "real_extract_sg",
    "Residual extract (SG)": "residual_extract_sg",
    "Alcohol content (% w/w)": "alcohol_content_pct_ww",
    "Degree of fermentation (%)": "fermentation_degree_pct",
    "Energy (kcal/100 mL)": "energy_kcal_per_100_ml",
    "Osmolality (mOsmol/kg)": "osmolality_mosm_per_kg",
}


def add_lineage(df, file_path, measurement_type):

    experiment_id = file_path.stem.removesuffix(
        f"_{measurement_type}"
    ).casefold()

    df["experiment_id"] = experiment_id

    if "small-scale" in experiment_id:
        df["cultivation_scale"] = "small-scale"

    elif "pilot-scale" in experiment_id:
        df["cultivation_scale"] = "pilot-scale"

    else:
        df["cultivation_scale"] = pd.NA

    df["source_file"] = file_path.relative_to(
        SOURCE_DIR
    ).as_posix()

    df["source_row_number"] = range(2, len(df) + 2)

    return df


def convert_numeric_columns(df, columns):

    for column in columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        ).astype("float64")

    return df


def transform_inline(df, file_path):

    expected_columns = set(INLINE_COLUMNS)

    if "Antifoam" in df.columns:
        expected_columns.add("Antifoam")

    elif "Antifoam volume (mL)" in df.columns:
        expected_columns.add("Antifoam volume (mL)")

    else:
        raise ValueError(
            f"Missing antifoam field: {file_path.name}"
        )

    if set(df.columns) != expected_columns:
        raise ValueError(
            f"Unexpected inline schema: {file_path.name}"
        )

    df = df.rename(columns=INLINE_COLUMNS)

    df = convert_numeric_columns(
        df,
        INLINE_COLUMNS.values(),
    )

    if "Antifoam" in df.columns:

        indicator = (
            df.pop("Antifoam")
            .astype("string")
            .str.strip()
            .str.lower()
        )

        boolean_values = {
            "true": True,
            "false": False,
            "1": True,
            "0": False,
            "1.0": True,
            "0.0": False,
        }

        invalid = (
            indicator.notna()
            & ~indicator.isin(boolean_values.keys())
        )

        if invalid.any():
            raise ValueError(
                f"Unexpected antifoam values: {file_path.name}"
            )

        df["antifoam_indicator"] = (
            indicator.map(boolean_values).astype("boolean")
        )

        df["antifoam_volume_ml"] = float("nan")

    else:

        df["antifoam_volume_ml"] = pd.to_numeric(
            df.pop("Antifoam volume (mL)"),
            errors="raise",
        ).astype("float64")

        df["antifoam_indicator"] = pd.Series(
            pd.NA,
            index=df.index,
            dtype="boolean",
        )

    return add_lineage(
        df,
        file_path,
        "inline",
    )


def transform_offline(df, file_path):

    if set(df.columns) != set(OFFLINE_COLUMNS):
        raise ValueError(
            f"Unexpected offline schema: {file_path.name}"
        )

    df = df.rename(columns=OFFLINE_COLUMNS)

    df = convert_numeric_columns(
        df,
        OFFLINE_COLUMNS.values(),
    )

    return add_lineage(
        df,
        file_path,
        "offline",
    )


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

    files = sorted(SOURCE_DIR.rglob("*.csv"))

    inline_tables = []
    offline_tables = []

    source_rows = 0

    print("\nYEAST CULTIVATION TRANSFORMATION")
    print("=" * 70)

    for file_path in files:

        df = pd.read_csv(file_path)

        source_rows += len(df)

        if file_path.stem.endswith("_inline"):

            inline_tables.append(
                transform_inline(df, file_path)
            )

        elif file_path.stem.endswith("_offline"):

            offline_tables.append(
                transform_offline(df, file_path)
            )

        else:
            raise ValueError(
                f"Unknown measurement type: {file_path.name}"
            )

    inline = pd.concat(
        inline_tables,
        ignore_index=True,
    )

    offline = pd.concat(
        offline_tables,
        ignore_index=True,
    )

    inline_ids = set(inline["experiment_id"])
    offline_ids = set(offline["experiment_id"])

    key_columns = [
        "experiment_id",
        "elapsed_time_h",
    ]

    inline_duplicates = inline.duplicated(
        subset=key_columns
    ).sum()

    offline_duplicates = offline.duplicated(
        subset=key_columns
    ).sum()

    if inline_duplicates or offline_duplicates:
        raise ValueError("Duplicate experiment-time keys found")

    if inline_ids != offline_ids:
        raise ValueError("Experiment pairing mismatch")

    total_output_rows = (
        save_parquet(inline, "yeast_inline_monitoring")
        + save_parquet(offline, "yeast_offline_measurements")
    )

    print("\nDATA QUALITY SUMMARY")
    print("=" * 70)

    print(f"Inline files: {len(inline_tables)}")
    print(f"Offline files: {len(offline_tables)}")
    print(f"Matching experiments: {len(inline_ids & offline_ids)}")

    print(f"Duplicate inline keys: {inline_duplicates}")
    print(f"Duplicate offline keys: {offline_duplicates}")

    print(
        "Antifoam indicator observations:",
        inline["antifoam_indicator"].notna().sum(),
    )

    print(
        "Antifoam volume observations:",
        inline["antifoam_volume_ml"].notna().sum(),
    )

    print(
        "Missing original gravity:",
        offline["original_gravity_sg"].isna().sum(),
    )

    print(
        "Missing fermentation degree:",
        offline["fermentation_degree_pct"].isna().sum(),
    )

    print("\nRECORD RECONCILIATION")
    print("=" * 70)

    print(f"Source records: {source_rows:,}")
    print(f"Output records: {total_output_rows:,}")

    if source_rows != total_output_rows:
        raise ValueError("Source and output record counts differ")

    print("Record reconciliation: PASSED")
    print("Transformation completed successfully")


if __name__ == "__main__":
    run_transformation()