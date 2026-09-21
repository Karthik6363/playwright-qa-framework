"""Page Object base.

Pages declare *what* fields they have (loaded from data/pages.json); this base
supplies every interaction, so a page object stays a description rather than a
pile of selectors.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from playwright.sync_api import Locator, Page

from framework import config, handlers
from framework.locators import HealLog, LocatorResolver

DATA = Path(__file__).resolve().parent.parent / "data"


def load_page_spec(key: str) -> dict[str, Any]:
    spec = json.loads((DATA / "pages.json").read_text())
    if key not in spec:
        raise KeyError(f"No page '{key}' in pages.json. Known: {sorted(spec)}")
    return spec[key]


class BasePage:
    page_key: str = ""

    def __init__(self, page: Page, heal_log: HealLog | None = None):
        self.page = page
        self.spec = load_page_spec(self.page_key)
        self.heal_log = heal_log if heal_log is not None else HealLog()
        self.resolver = LocatorResolver(page, self.heal_log)
        page.set_default_timeout(config.ACTION_TIMEOUT_MS)

    # ---------- navigation ----------
    def open(self) -> "BasePage":
        self.page.goto(config.url(self.spec["path"]), wait_until="domcontentloaded")
        return self

    # ---------- elements ----------
    def field_names(self) -> list[str]:
        return list(self.spec["fields"])

    def locator(self, name: str) -> Locator:
        fields = self.spec["fields"]
        if name not in fields:
            raise KeyError(f"'{name}' is not a field of {self.page_key}. Known: {sorted(fields)}")
        return self.resolver.resolve(name, fields[name]["locator"])

    def control(self, name: str) -> Locator:
        return self.locator(name)

    # ---------- interaction ----------
    def set(self, name: str, value: Any) -> "BasePage":
        kind = self.spec["fields"][name].get("type", "text")
        handlers.apply(kind, self.locator(name), value)
        return self

    def fill_all(self, values: dict[str, Any]) -> "BasePage":
        for name, value in values.items():
            self.set(name, value)
        return self

    def submit(self) -> "BasePage":
        self.resolver.resolve("submit", self.spec["submit"]).click()
        return self

    # ---------- assertions ----------
    def error_for(self, name: str) -> str:
        slot = self.page.locator(f"[data-error-for='{name}']")
        return (slot.inner_text() or "").strip() if slot.count() and slot.is_visible() else ""

    def visible_errors(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for name in self.field_names():
            msg = self.error_for(name)
            if msg:
                out[name] = msg
        return out

    def banner(self) -> str:
        b = self.page.locator("#banner")
        return (b.inner_text() or "").strip() if b.count() and b.is_visible() else ""

    def label_text(self, name: str) -> str:
        """The label the user actually sees.

        Read through the resolved control rather than a hard-coded id, so it
        still reports correctly after the ids have been rewritten.
        """
        return (self.locator(name).evaluate(
            """el => {
                if (el.labels && el.labels.length) return el.labels[0].innerText;
                const byFor = el.id && document.querySelector(`label[for="${el.id}"]`);
                if (byFor) return byFor.innerText;
                const parent = el.closest('label');
                return parent ? parent.innerText : '';
            }"""
        ) or "").strip()
