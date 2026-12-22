from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "product_quality"


def inspect_workbooks():
    files = sorted(DATA_DIR.glob("*.xlsx"))

    total_worksheets = 0

    print("\nPRODUCT QUALITY DATASET")
    print("=" * 70)
    print(f"Excel workbooks: {len(files)}")

    for file_path in files:

        with pd.ExcelFile(file_path) as workbook:

            total_worksheets += len(workbook.sheet_names)

            print("\n" + "=" * 70)
            print(f"Workbook: {file_path.name}")
            print(f"Worksheets: {workbook.sheet_names}")
            print("=" * 70)

            for sheet_name in workbook.sheet_names:

                df = pd.read_excel(
                    workbook,
                    sheet_name=sheet_name,
                    header=None,
                )

                print(f"\nWorksheet: {sheet_name}")
                print(f"Worksheet rows: {len(df):,}")
                print(f"Columns: {len(df.columns)}")

                print("\nFirst 10 worksheet rows:")
                print(
                    df.head(10).to_string(
                        index=False,
                        header=False,
                    )
                )

    print("\n" + "=" * 70)
    print("INSPECTION SUMMARY")
    print("=" * 70)
    print(f"Total workbooks: {len(files)}")
    print(f"Total worksheets: {total_worksheets}")


if __name__ == "__main__":
    inspect_workbooks()