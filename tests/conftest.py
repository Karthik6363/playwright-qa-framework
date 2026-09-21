from __future__ import annotations

import json
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from framework import config
from framework.locators import HealLog
from framework.timeouts import time_limit

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session", autouse=True)
def demo_server():
    """Serve the app under test locally so the run never depends on a network."""
    port = _free_port()
    config.BASE_URL = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "demo_app" / "server.py"), "--port", str(port)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(100):  # wait for the port to accept connections
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                break
        except OSError:
            time.sleep(0.05)
    else:
        proc.kill()
        raise RuntimeError("demo app did not start")
    yield config.BASE_URL
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=config.HEADLESS)
        yield b
        b.close()


@pytest.fixture
def page(browser):
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    yield pg
    ctx.close()


@pytest.fixture
def heal_log() -> HealLog:
    return HealLog()


@pytest.fixture(scope="session")
def negative_data() -> dict:
    return json.loads((DATA / "negative_cases.json").read_text())


# --------------------------------------------------------------------------
# A hung test must never cost the whole run: abort it and carry on, so the
# suite always finishes and always produces a report.
# --------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    with time_limit(config.TEST_TIMEOUT_S):
        yield


# Attach evidence to the report rather than making anyone re-run the suite.
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    try:
        import allure
    except ImportError:
        return
    log = item.funcargs.get("heal_log")
    if log is not None and log:
        allure.attach(log.summary(), "self-healing log", allure.attachment_type.TEXT)
    pg = item.funcargs.get("page")
    if report.failed and pg is not None:
        allure.attach(pg.screenshot(full_page=True), "screenshot", allure.attachment_type.PNG)
