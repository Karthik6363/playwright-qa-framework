from pages.register_page import RegisterPage


def test_all_fields_valid_creates_account(page, heal_log, negative_data):
    reg = RegisterPage(page, heal_log).open()
    reg.register(negative_data["valid_baseline"])
    assert reg.succeeded(), f"expected success, got errors: {reg.visible_errors()}"
    assert reg.visible_errors() == {}


def test_every_declared_field_is_reachable(page, heal_log):
    """The page object and the application agree on the field set."""
    reg = RegisterPage(page, heal_log).open()
    for name in reg.field_names():
        assert reg.locator(name).count() == 1, f"field '{name}' did not resolve"
