from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


def read_excel_pandas(
    file_path: str | Path, sheet_name: str = "Employees") -> list[dict]:

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    df = pd.read_excel(
        file_path, sheet_name=sheet_name, dtype=str, keep_default_na=False
    )

    return df.to_dict(orient="records")


def read_excel_openpyxl(
    file_path: str | Path, sheet_name: str = "Employees"
) -> list[dict]:

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    workbook = load_workbook(file_path, read_only=True, data_only=True)

    try:
        sheet = workbook[sheet_name]

        rows = sheet.iter_rows(values_only=True)

        headers = next(rows)

        return [dict(zip(headers, row)) for row in rows]

    finally:
        workbook.close()
