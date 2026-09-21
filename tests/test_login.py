import pytest

from pages.login_page import LoginPage


def test_valid_credentials_sign_in(page, heal_log):
    login = LoginPage(page, heal_log).open()
    login.sign_in("demo.user", "Passw0rd123")
    assert login.signed_in(), "valid credentials should reach the profile page"


@pytest.mark.parametrize(
    "username,password,field,expected",
    [
        ("", "Passw0rd123", "username", "Username is required"),
        ("demo.user", "", "password", "Password is required"),
    ],
    ids=["username_empty", "password_empty"],
)
def test_missing_credential_is_rejected(page, heal_log, username, password, field, expected):
    login = LoginPage(page, heal_log).open()
    login.sign_in(username, password)
    assert login.error_for(field) == expected
    assert not login.signed_in()


def test_wrong_password_shows_banner_not_field_error(page, heal_log):
    login = LoginPage(page, heal_log).open()
    login.sign_in("demo.user", "WrongPassword1")
    assert login.banner() == "Invalid username or password"
    assert not login.signed_in()
