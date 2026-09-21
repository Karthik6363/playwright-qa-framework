"""Two-way field-label guard.

Checks the rendered form against the specification in both directions, so a
field that was silently *added* is caught as loudly as one that vanished.
"""
import pytest

from framework.base_page import load_page_spec
from framework.label_guard import compare
from pages.login_page import LoginPage
from pages.register_page import RegisterPage

PAGES = [("login", LoginPage), ("register", RegisterPage)]


@pytest.mark.parametrize("key,page_cls", PAGES, ids=[k for k, _ in PAGES])
def test_labels_match_specification_both_ways(page, heal_log, key, page_cls):
    expected = {n: f["label"] for n, f in load_page_spec(key)["fields"].items()}
    po = page_cls(page, heal_log).open()
    actual = {n: po.label_text(n) for n in po.field_names()}

    diff = compare(expected, actual)
    assert diff.clean, diff.report()


def test_guard_detects_a_renamed_label(page, heal_log):
    """The guard must fail when a label changes - otherwise it proves nothing."""
    po = RegisterPage(page, heal_log).open()
    expected = {n: f["label"] for n, f in load_page_spec("register")["fields"].items()}
    actual = {n: po.label_text(n) for n in po.field_names()}
    actual["phone"] = "Mobile Number"                      # simulate a UI rename

    diff = compare(expected, actual)
    assert not diff.clean
    assert diff.renamed["phone"] == ("Phone Number", "Mobile Number")


def test_guard_detects_a_silently_added_field(page, heal_log):
    po = RegisterPage(page, heal_log).open()
    expected = {n: f["label"] for n, f in load_page_spec("register")["fields"].items()}
    actual = {n: po.label_text(n) for n in po.field_names()}
    actual["referralCode"] = "Referral Code"               # shipped without agreement

    diff = compare(expected, actual)
    assert not diff.clean
    assert "referralCode" in diff.added
