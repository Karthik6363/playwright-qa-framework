"""Negative validation, one rule at a time.

Each case fills every field with valid data and then breaks exactly one thing.
Both halves of the assertion matter:

  1. the expected message appears on the field under test, and
  2. no *other* field reported an error - unless the data declares a genuine
     cascade in "also_errors".

Without (2) a negative test can pass because the form was empty rather than
because the rule works - it proves nothing while looking green.
"""
import json
from pathlib import Path

import pytest

from pages.register_page import RegisterPage

CASES = json.loads((Path(__file__).resolve().parent.parent / "data" / "negative_cases.json").read_text())


@pytest.mark.parametrize("case", CASES["cases"], ids=[c["id"] for c in CASES["cases"]])
def test_single_invalid_field_is_rejected(page, heal_log, case):
    values = dict(CASES["valid_baseline"])
    values[case["field"]] = case["value"]
    values.update(case.get("also", {}))          # keep dependent fields consistent

    reg = RegisterPage(page, heal_log).open()
    reg.register(values)

    errors = reg.visible_errors()
    assert errors.get(case["field"]) == case["expected_error"], (
        f"expected {case['field']} -> '{case['expected_error']}', got {errors}"
    )
    unrelated = {k: v for k, v in errors.items() if k != case["field"]}
    expected_cascade = case.get("also_errors", {})
    assert unrelated == expected_cascade, (
        f"only '{case['field']}'{' and ' + ', '.join(expected_cascade) if expected_cascade else ''} "
        f"should fail; also saw {set(unrelated) - set(expected_cascade)}"
    )
    assert not reg.succeeded(), "an invalid form must not report success"
