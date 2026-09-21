"""Self-healing locators under a simulated front-end rebuild.

Running the app with ?drift=1 renames every element id, which is what a
front-end rewrite does to a suite built on id selectors. These tests assert
three things:

  1. the suite still passes -- fields resolve through a fallback strategy;
  2. the healing is *reported*, so stale selectors get fixed deliberately
     rather than discovered by a red build;
  3. fields carrying a data-testid need no healing at all -- which is the
     argument for asking developers to add them.
"""
import pytest

from framework import config
from pages.register_page import RegisterPage


@pytest.fixture
def drifted(monkeypatch):
    monkeypatch.setattr(config, "DRIFT", True)
    yield


def test_suite_survives_an_id_rebuild(page, heal_log, negative_data, drifted):
    reg = RegisterPage(page, heal_log).open()
    reg.register(negative_data["valid_baseline"])
    assert reg.succeeded(), f"drifted build should still register: {reg.visible_errors()}"


def test_healing_is_reported_not_silent(page, heal_log, drifted):
    reg = RegisterPage(page, heal_log).open()
    for name in reg.field_names():
        reg.locator(name)

    assert heal_log, "an id rebuild must produce heal events, not silence"
    healed = {e.field_name for e in heal_log.events}
    assert "fullName" in healed
    assert all(e.recovered_with == "label" for e in heal_log.events), heal_log.summary()


def test_testid_fields_never_need_healing(page, heal_log, drifted):
    """'email' carries a data-testid; a rebuild of ids must not touch it."""
    reg = RegisterPage(page, heal_log).open()
    reg.locator("email")
    assert not heal_log, f"data-testid should be rebuild-proof, but: {heal_log.summary()}"


def test_a_genuinely_absent_field_still_fails(page, heal_log):
    """Healing must not paper over a field that is actually gone."""
    reg = RegisterPage(page, heal_log).open()
    with pytest.raises(LookupError, match="genuinely absent"):
        reg.resolver.resolve("ghost", {"id": "no-such-field", "label": "No Such Field"})
