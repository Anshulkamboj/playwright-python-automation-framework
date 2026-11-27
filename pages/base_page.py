from pathlib import Path
from playwright.async_api import Page, Locator, expect


class BasePage:

    def __init__(self, page: Page):
        self.page = page

    async def navigate(self, url: str):
        await self.page.goto(url)

    async def click(self, locator: Locator):
        await locator.click()

    async def fill(self, locator: Locator, value: str):
        await locator.fill(value)

    async def get_text(self, locator: Locator):
        return await locator.inner_text()

    async def verify_visible(self, locator: Locator):
        await expect(locator).to_be_visible()

    async def verify_text(self, locator: Locator, expected_text: str):
        await expect(locator).to_have_text(expected_text)

    async def select_dropdown(self, locator: Locator, value: str):
        await locator.select_option(value=value)

    async def upload_file(self, locator: Locator, file_path: str):
        await locator.set_input_files(file_path)

    async def download_file(self, locator: Locator, destination: str):
        async with self.page.expect_download() as download_info:
            await locator.click()

        download = await download_info.value
        await download.save_as(destination)

        return Path(destination)

    async def take_screenshot(self, file_path: str):
        await self.page.screenshot(path=file_path, full_page=True)
