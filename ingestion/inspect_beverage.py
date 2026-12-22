from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "beverage_bottling"
    / "production_raw.xlsx"
)


def inspect_workbook():
    workbook = pd.ExcelFile(FILE_PATH)

    print("\nBEVERAGE BOTTLING DATASET")
    print("=" * 70)

    print(f"\nNumber of worksheets: {len(workbook.sheet_names)}")
    print(f"Worksheets: {workbook.sheet_names}")

    for sheet_name in workbook.sheet_names:
        df = pd.read_excel(workbook, sheet_name=sheet_name)

        print("\n" + "=" * 70)
        print(f"Worksheet: {sheet_name}")
        print("=" * 70)

        print(f"\nRows: {len(df):,}")
        print(f"Columns: {len(df.columns)}")

        print("\nColumn names and data types:")
        print(df.dtypes.to_string())

        print("\nMissing values:")
        print(df.isnull().sum().to_string())

        print(f"\nDuplicate rows: {df.duplicated().sum():,}")

        print("\nFirst 3 records:")
        print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    inspect_workbook()