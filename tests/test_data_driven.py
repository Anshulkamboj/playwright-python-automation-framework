from pathlib import Path
import pytest
from utils.csv_reader import read_csv
from utils.excel_reader import read_excel_pandas
from utils.data_validator import validate_employee

DATA_DIR = Path(__file__).resolve().parents[1] / "resources" / "test_data"

csv_data = read_csv(DATA_DIR / "employees.csv")

excel_data = read_excel_pandas(DATA_DIR / "employees.xlsx")


@pytest.mark.data_driven
@pytest.mark.parametrize(
    "record", csv_data, ids=[record["employee_id"] for record in csv_data]
)
def test_csv_employee_validation(record, logger):

    logger.info(f"Validating CSV record: {record['employee_id']}")

    errors = validate_employee(record)

    actual_status = "Rejected" if errors else "Success"

    expected_status = record["expected_status"]

    assert actual_status == expected_status, (
        f"Employee: {record['employee_id']} | "
        f"Expected: {expected_status} | "
        f"Actual: {actual_status} | "
        f"Errors: {errors}"
    )


@pytest.mark.data_driven
@pytest.mark.parametrize(
    "record", excel_data, ids=[record["employee_id"] for record in excel_data]
)
def test_excel_employee_validation(record, logger):

    logger.info(f"Validating Excel record: {record['employee_id']}")

    errors = validate_employee(record)

    actual_status = "Rejected" if errors else "Success"

    expected_status = record["expected_status"]

    assert actual_status == expected_status, (
        f"Employee: {record['employee_id']} | "
        f"Expected: {expected_status} | "
        f"Actual: {actual_status} | "
        f"Errors: {errors}"
    )
