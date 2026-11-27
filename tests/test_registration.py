from uuid import uuid4

from playwright.async_api import Page, expect
from pages.register_page import Registration_Page


async def test_valid_registration(page: Page, logger):

    registration_page = Registration_Page(page)

    username = f"user-{uuid4().hex[:8]}"
    password = "Testing@123"

    logger.info("Opening the Registration Page")
    await registration_page.registration_url()

    logger.info("Verifying registration fields")
    await expect(registration_page.username).to_be_visible()
    await expect(registration_page.password).to_be_visible()
    await expect(registration_page.confirmPassword).to_be_visible()
    await expect(registration_page.registor_button).to_be_visible()

    logger.info(f"Registering user: {username}")

    await registration_page.registration_page(username, password, password)

    logger.info("Verifying successful registration")

    await expect(page.locator("#flash")).to_contain_text("Successfully registered")

    logger.info("Registration test completed")
