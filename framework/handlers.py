"""Handler registry.

Every control type the application uses is filled by one registered handler.
Test data then describes *what* to enter; Python holds only the logic for
*how* a control of that kind is operated.

The payoff: adding a test case is editing JSON. A new control type is the only
thing that needs code, and it is one function.
"""
from __future__ import annotations

from typing import Callable

from playwright.sync_api import Locator

Handler = Callable[[Locator, object], None]
_REGISTRY: dict[str, Handler] = {}


def handler(kind: str) -> Callable[[Handler], Handler]:
    def register(fn: Handler) -> Handler:
        _REGISTRY[kind] = fn
        return fn
    return register


@handler("text")
@handler("password")
@handler("date")
def _fill_text(loc: Locator, value: object) -> None:
    loc.fill("" if value is None else str(value))


@handler("select")
def _select_option(loc: Locator, value: object) -> None:
    loc.select_option("" if value is None else str(value))


@handler("checkbox")
def _set_checkbox(loc: Locator, value: object) -> None:
    loc.set_checked(bool(value))


def apply(kind: str, loc: Locator, value: object) -> None:
    try:
        _REGISTRY[kind](loc, value)
    except KeyError:
        raise NotImplementedError(
            f"No handler registered for control type '{kind}'. "
            f"Known types: {sorted(_REGISTRY)}"
        ) from None


def known_kinds() -> list[str]:
    return sorted(_REGISTRY)
