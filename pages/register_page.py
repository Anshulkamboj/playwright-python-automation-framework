from playwright.async_api import Page
from pages.base_page import BasePage


class Registration_Page(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)

        self.username = page.locator("#username")
        self.password = page.locator("#password")
        self.confirmPassword = page.locator("#confirmPassword")

        self.registor_button = page.get_by_role("button", name="Register", exact=True)

    async def registration_url(self):
        await self.navigate("/register")

    async def registration_page(
        self, username: str, password: str, confirmPassword: str
    ):
        await self.fill(self.username, username)
        await self.fill(self.password, password)
        await self.fill(self.confirmPassword, confirmPassword)
        await self.click(self.registor_button)
