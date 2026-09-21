"""Per-test timeout.

A hung test must not cost the whole run. The suite's job is to always finish
and always leave a report; a case that stalls is aborted and recorded as a
failure so the remaining tests still execute.
"""
from __future__ import annotations

import signal
from contextlib import contextmanager


class TestTimeout(Exception):
    pass


@contextmanager
def time_limit(seconds: int):
    def _raise(signum, frame):
        raise TestTimeout(f"test exceeded its {seconds}s limit and was aborted")

    previous = signal.signal(signal.SIGALRM, _raise)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
