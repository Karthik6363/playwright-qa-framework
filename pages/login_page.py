"""Login page.

Deliberately thin: the field set and its selectors live in data/pages.json,
and every interaction comes from BasePage. A page object here describes the
page's *behaviour*, not its markup.
"""
from framework.base_page import BasePage


class LoginPage(BasePage):
    page_key = "login"

    def sign_in(self, username: str, password: str) -> "LoginPage":
        self.fill_all({"username": username, "password": password})
        self.submit()
        return self

    def signed_in(self) -> bool:
        return self.page.locator("#profileHeading").count() == 1
