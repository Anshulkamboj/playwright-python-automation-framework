from playwright.async_api import Page
from pages.base_page import BasePage


class LoginPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)

        self.username = page.locator("#username")
        self.password = page.locator("#password")
        self.login_button = page.locator("#submit-login")

    async def login_url(self):
        await self.navigate("/login")

    async def login(self, username: str, password: str):
        await self.fill(self.username, username)
        await self.fill(self.password, password)
        await self.click(self.login_button)
