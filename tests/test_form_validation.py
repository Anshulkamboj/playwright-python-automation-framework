
import re
from pathlib import Path
from uuid import uuid4

import pytest
from playwright.async_api import Page, expect

from pages.register_page import Registration_Page
from utils.csv_reader import read_csv

DATA_DIR = Path(__file__).resolve().parents[1] / "resources" / "test_data"

registration_data = read_csv(DATA_DIR / "registration.csv")


# Prepare data-driven parameters with known failure handling
registration_parameters = [
    pytest.param(
        record,
        id=record["test_id"],
        marks=pytest.mark.xfail(
            reason="Known issue: Application accepts uppercase username",
            strict=True,
            raises=AssertionError,
        ),
    )
    if record["test_id"] == "TC003"
    else pytest.param(record, id=record["test_id"])
    for record in registration_data
]


# TC001 to TC009 - Username validation
@pytest.mark.data_driven
@pytest.mark.parametrize("record", registration_parameters)
async def test_registration_validation(page: Page, logger, record):

    registration_page = Registration_Page(page)

    username = record["username_template"].replace("{unique}", uuid4().hex)

    password = "Testing@123"
    expected_message = record["expected_message"]

    logger.info(f"Executing: {record['test_id']}")
    logger.info(f"Username: {username}")
    logger.info(f"Username length: {len(username)}")

    await registration_page.registration_url()

    await registration_page.registration_page(username, password, password)

    logger.info(f"Expected message: {expected_message}")

    await expect(page.locator("#flash")).to_contain_text(expected_message)

    logger.info("Validation completed successfully")


# TC010 to TC012 - Mandatory field validation
@pytest.mark.data_driven
@pytest.mark.negative
@pytest.mark.parametrize(
    "empty_field",
    ["username", "password", "confirmPassword"],
    ids=["TC010", "TC011", "TC012"],
)
async def test_registration_required_fields(page: Page, logger, empty_field):

    registration_page = Registration_Page(page)

    data = {
        "username": f"user-{uuid4().hex[:8]}",
        "password": "Testing@123",
        "confirmPassword": "Testing@123",
    }

    data[empty_field] = ""

    logger.info(f"Validating empty field: {empty_field}")

    await registration_page.registration_url()

    await registration_page.registration_page(
        data["username"],
        data["password"],
        data["confirmPassword"],
    )

    logger.info("Verifying mandatory field error message")

    await expect(page.locator("#flash")).to_contain_text("All fields are required.")

    logger.info("Verifying user remains on registration page")

    await expect(page).to_have_url(re.compile(r"/register/?$"))

    logger.info("Mandatory field validation completed")


# TC013 - Password mismatch validation
@pytest.mark.negative
async def test_registration_password_mismatch(page: Page, logger):

    registration_page = Registration_Page(page)

    username = f"user-{uuid4().hex[:8]}"

    logger.info("Executing: TC013")
    logger.info("Opening the Registration Page")

    await registration_page.registration_url()

    logger.info("Submitting mismatched passwords")

    await registration_page.registration_page(
        username,
        "Testing@123",
        "Testing@456",
    )

    logger.info("Verifying password mismatch error message")

    await expect(page.locator("#flash")).to_contain_text(
        re.compile(r"password.*match", re.IGNORECASE)
    )

    logger.info("Verifying user remains on registration page")

    await expect(page).to_have_url(re.compile(r"/register/?$"))

    logger.info("Password mismatch validation completed")
