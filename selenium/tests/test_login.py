import pytest

from pages.login_page import LoginPage

from config.settings import (
    STUDENT_USERNAME,
    STUDENT_PASSWORD
)


@pytest.fixture
def login_page(driver):

    page = LoginPage(driver)

    page.open_login()

    return page


def test_login_page_opens(login_page):

    assert "/login" in login_page.current_url()


def test_password_is_hidden(login_page):

    assert login_page.get_password_type() == "password"


@pytest.mark.skipif(
    not STUDENT_USERNAME or not STUDENT_PASSWORD,
    reason="Chưa cấu hình tài khoản kiểm thử"
)
def test_login_with_valid_account(login_page):

    login_page.login(
        STUDENT_USERNAME,
        STUDENT_PASSWORD
    )

    assert login_page.is_dashboard()