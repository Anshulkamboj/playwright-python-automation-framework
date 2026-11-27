import re
from pathlib import Path

from playwright.async_api import Page, expect

from pages.base_page import BasePage


class BulkUploadPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)

        self.file_input = page.locator('input[type="file"]')

        self.upload_button = page.get_by_role("button", name="Upload", exact=True)

    async def open_upload_page(self):
        await self.navigate("/upload")

    async def submit_file(self, file_path: Path):

        await self.upload_file(self.file_input, str(file_path))

        await self.click(self.upload_button)

    async def open_download_page(self):
        await self.navigate("/download")

    async def get_uploaded_file_link(self, filename: str):

        file_link = self.page.get_by_role(
            "link", name=re.compile(re.escape(filename) + r"$")
        )

        await expect(file_link).to_be_visible(timeout=15000)

        return file_link

    async def download_uploaded_file(self, filename: str, destination: Path):

        file_link = await self.get_uploaded_file_link(filename)

        return await self.download_file(file_link, str(destination))
