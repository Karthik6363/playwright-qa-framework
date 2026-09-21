"""Tiny self-contained app under test.

Serving the suite's target locally keeps the test run hermetic: no external
site, no network flakiness, identical behaviour on a laptop and in CI.

Pass ?drift=1 to any page to render it with changed element ids. That
simulates a front-end rebuild and is what the self-healing locator tests
exercise.
"""
import argparse
import functools
import http.server
import socketserver
from pathlib import Path

STATIC = Path(__file__).parent / "static"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(STATIC), **kw)

    def log_message(self, *a):  # keep the test output clean
        pass


def serve(port: int) -> None:
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        print(f"demo app on http://127.0.0.1:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8100)
    serve(p.parse_args().port)
