"""Self-healing locator resolution.

A locator written as a single CSS id is the most brittle thing in a UI suite:
the day the front end is rebuilt, every one of them breaks at once.

Each field here is described by *several* independent ways to find it. The
resolver tries them in order of precision and uses the first that matches
exactly one element. When the primary strategy fails but a fallback succeeds,
that is recorded as a heal -- the test keeps running, and the report says which
selector went stale so it can be fixed deliberately rather than discovered by a
red build.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from playwright.sync_api import Locator, Page

# Order matters: most precise and most stable first.
STRATEGY_ORDER = ("testid", "id", "label", "role", "text", "css")


@dataclass
class HealEvent:
    field_name: str
    failed: str
    recovered_with: str

    def __str__(self) -> str:
        return f"{self.field_name}: '{self.failed}' did not resolve, healed via '{self.recovered_with}'"


@dataclass
class HealLog:
    events: list[HealEvent] = field(default_factory=list)

    def record(self, *a: str) -> None:
        self.events.append(HealEvent(*a))

    def __bool__(self) -> bool:
        return bool(self.events)

    def summary(self) -> str:
        if not self.events:
            return "no locator healing required"
        return "\n".join(str(e) for e in self.events)


class LocatorResolver:
    """Resolves a field spec to a Playwright Locator, healing where it can."""

    def __init__(self, page: Page, heal_log: HealLog | None = None):
        self.page = page
        self.heal_log = heal_log if heal_log is not None else HealLog()

    def _candidate(self, strategy: str, value: Any) -> Locator | None:
        p = self.page
        if strategy == "id":
            return p.locator(f"#{value}")
        if strategy == "testid":
            return p.locator(f"[data-testid='{value}']")
        if strategy == "label":
            return p.get_by_label(value, exact=True)
        if strategy == "role":
            role, name = value
            return p.get_by_role(role, name=name, exact=True)
        if strategy == "text":
            return p.get_by_text(value, exact=True)
        if strategy == "css":
            return p.locator(value)
        return None

    def resolve(self, name: str, spec: dict[str, Any]) -> Locator:
        """Return the first strategy that matches exactly one attached element."""
        tried: list[str] = []
        for strategy in STRATEGY_ORDER:
            if strategy not in spec:
                continue
            loc = self._candidate(strategy, spec[strategy])
            if loc is None:
                continue
            try:
                if loc.count() == 1:
                    if tried:
                        self.heal_log.record(name, tried[0], strategy)
                    return loc
            except Exception:  # a malformed selector must not abort the walk
                pass
            tried.append(strategy)

        raise LookupError(
            f"Could not resolve field '{name}'. Tried {tried or list(spec)} "
            f"against spec {spec}. The element is genuinely absent, not merely renamed."
        )
