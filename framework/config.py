"""Runtime configuration. Everything overridable from the environment so the
same suite runs unchanged on a laptop and in CI."""
import os

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8100")
HEADLESS = os.getenv("HEADLESS", "1") != "0"
# A single test may never hang the whole run (see framework/timeouts.py).
TEST_TIMEOUT_S = int(os.getenv("TEST_TIMEOUT_S", "45"))
ACTION_TIMEOUT_MS = int(os.getenv("ACTION_TIMEOUT_MS", "5000"))
# Render the app with rewritten element ids, simulating a front-end rebuild.
DRIFT = os.getenv("DRIFT", "0") == "1"


def url(path: str) -> str:
    sep = "&" if "?" in path else "?"
    return f"{BASE_URL}/{path.lstrip('/')}" + (f"{sep}drift=1" if DRIFT else "")
