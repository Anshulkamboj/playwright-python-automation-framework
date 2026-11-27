from pathlib import Path
from uuid import uuid4
import shutil

import pandas as pd
import pytest
from playwright.async_api import Page

from pages.bulk_upload_page import BulkUploadPage
from utils.data_validator import validate_records

DATA_DIR = Path(__file__).resolve().parents[1] / "resources" / "test_data"


@pytest.mark.bulk_upload
@pytest.mark.data_driven
@pytest.mark.parametrize(
    "filename", ["employees.csv", "employees.xlsx"], ids=["CSV-Upload", "Excel-Upload"]
)
async def test_bulk_file_upload(page: Page, logger, filename, tmp_path):

    upload_page = BulkUploadPage(page)

    source_path = DATA_DIR / filename

    # Generate a unique filename
    unique_filename = f"{uuid4().hex[:8]}-{filename}"

    upload_path = tmp_path / unique_filename

    shutil.copyfile(source_path, upload_path)

    logger.info(f"Uploading file: {unique_filename}")

    await upload_page.open_upload_page()

    await upload_page.submit_file(upload_path)

    logger.info("Opening download page")

    await upload_page.open_download_page()

    logger.info("Verifying uploaded file is available")

    await upload_page.get_uploaded_file_link(unique_filename)

    logger.info("File upload verified successfully")

    # Download the uploaded file
    download_path = tmp_path / f"downloaded-{filename}"

    await upload_page.download_uploaded_file(unique_filename, download_path)

    assert download_path.is_file(), "Downloaded file does not exist"

    # Verify file integrity
    assert download_path.read_bytes() == (
        source_path.read_bytes()
    ), "Uploaded and downloaded files are different"

    logger.info("File integrity verified")

    # Read downloaded file using Pandas
    if download_path.suffix == ".csv":

        df = pd.read_csv(download_path, dtype=str, keep_default_na=False)

    else:

        df = pd.read_excel(
            download_path, sheet_name="Employees", dtype=str, keep_default_na=False
        )

    records = df.to_dict(orient="records")

    result = validate_records(records)

    logger.info(f"Total records: {result['total']}")
    logger.info(f"Successful records: {result['success_count']}")
    logger.info(f"Rejected records: {result['rejected_count']}")

    # Validate record counts
    assert result["total"] == 6
    assert result["success_count"] == 3
    assert result["rejected_count"] == 3

    # Validate individual record status
    processed_records = result["successful_records"] + result["rejected_records"]

    for record in processed_records:

        assert record["actual_status"] == record["expected_status"], (
            f"Validation failed for " f"{record['employee_id']}"
        )

    logger.info(
        "File upload, download and local data " "validation completed successfully"
    )
