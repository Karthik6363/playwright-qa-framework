"""Registration page."""
from typing import Any

from framework.base_page import BasePage


class RegisterPage(BasePage):
    page_key = "register"

    def register(self, values: dict[str, Any]) -> "RegisterPage":
        self.fill_all(values)
        self.submit()
        return self

    def succeeded(self) -> bool:
        return self.banner() == "Account created successfully"
