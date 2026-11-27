import csv
from pathlib import Path


def read_csv(file_path: str | Path) -> list[dict]:

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    with file_path.open(mode="r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        return list(reader)
