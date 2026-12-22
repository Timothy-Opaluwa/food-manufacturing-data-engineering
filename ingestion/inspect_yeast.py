from pathlib import Path
from collections import Counter

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "yeast_cultivation"
    / "extracted"
)


def inspect_dataset():
    csv_files = sorted(DATA_DIR.rglob("*.csv"))
    excel_files = sorted(DATA_DIR.rglob("*.xlsx"))

    print("\nYEAST CULTIVATION DATASET")
    print("=" * 70)

    print(f"CSV files: {len(csv_files)}")
    print(f"Excel files: {len(excel_files)}")

    file_counts = Counter()
    row_counts = Counter()
    schemas = Counter()
    samples = {}

    for file_path in csv_files:
        df = pd.read_csv(file_path)

        filename = file_path.stem.lower()

        if "offline" in filename:
            category = "Offline laboratory"

        elif "inline" in filename:
            category = "Inline sensor"

        else:
            category = "Unclassified"

        file_counts[category] += 1
        row_counts[category] += len(df)

        schemas[(category, tuple(df.columns))] += 1

        if category not in samples:
            samples[category] = (file_path.name, df)

    print("\nDATA VOLUME")
    print("=" * 70)

    for category in file_counts:
        print(f"\nCategory: {category}")
        print(f"Files: {file_counts[category]}")
        print(f"Rows: {row_counts[category]:,}")

    print(f"\nTotal CSV records: {sum(row_counts.values()):,}")
    print(f"Distinct schemas: {len(schemas)}")

    for category, (filename, df) in samples.items():
        print("\n" + "=" * 70)
        print(f"Category: {category}")
        print(f"Sample file: {filename}")
        print("=" * 70)

        print(f"Rows: {len(df):,}")
        print(f"Columns: {len(df.columns)}")

        print("\nColumn names and data types:")
        print(df.dtypes.to_string())

        print("\nMissing values:")
        print(df.isnull().sum().to_string())

        print(f"\nDuplicate rows: {df.duplicated().sum():,}")

        if not df.empty:
            print("\nFirst record:")
            print(df.iloc[0].to_string())


if __name__ == "__main__":
    inspect_dataset()