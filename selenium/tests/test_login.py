import pytest

from config.settings import (
    STUDENT_EMAIL,
    STUDENT_PASSWORD,
    STUDENT_USERNAME,
)
from pages.login_page import LoginPage


@pytest.fixture
def login_page(driver):
    page = LoginPage(driver)
    page.open_login()
    return page


@pytest.mark.case_id("LG01")
def test_LG01_login_page_displays_controls_and_masks_password(login_page):
    assert login_page.find_visible("form").is_displayed()
    assert login_page.find_visible("username").is_displayed()
    assert login_page.find_visible("password").is_displayed()
    assert login_page.find_visible("submit").is_displayed()
    assert login_page.get_password_type() == "password"


@pytest.mark.case_id("LG02")
def test_LG02_both_login_fields_are_required(login_page):
    login_page.click_login()

    assert "Vui lòng nhập thông tin username" in login_page.get_error_text()
    assert login_page.find_visible("username").get_attribute("aria-invalid") == "true"
    assert login_page.find_visible("password").get_attribute("aria-invalid") == "true"


@pytest.mark.case_id("LG03")
def test_LG03_username_over_fifty_characters_is_rejected(login_page):
    login_page.enter_username("u" * 51)
    login_page.enter_password("not-a-real-password")
    login_page.click_login()

    assert login_page.get_error_text() == "Username có nhiều nhất 50 ký tự"


@pytest.mark.case_id("LG04")
def test_LG04_password_over_fifty_characters_is_rejected(login_page):
    login_page.enter_username("qa-student-001")
    login_page.enter_password("p" * 51)
    login_page.click_login()

    assert login_page.get_error_text() == "Password có nhiều nhất 50 ký tự"


@pytest.mark.case_id("LG05")
def test_LG05_student_can_sign_in_with_username(driver):
    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Configure the synthetic Selenium student account first")

    page = LoginPage(driver)
    page.open_login()
    page.login(STUDENT_USERNAME, STUDENT_PASSWORD)

    assert page.is_dashboard()


@pytest.mark.case_id("LG06")
def test_LG06_student_can_sign_in_with_email(driver):
    if not STUDENT_EMAIL or not STUDENT_PASSWORD:
        pytest.skip("Configure the synthetic Selenium student email and password first")

    page = LoginPage(driver)
    page.open_login()
    page.login(STUDENT_EMAIL, STUDENT_PASSWORD)

    assert page.is_dashboard()


@pytest.mark.case_id("LG07")
def test_LG07_invalid_credentials_do_not_echo_password_or_leave_login(login_page):
    secret = "not-a-real-password-qa-check"
    login_page.login("unknown-user@selenium.test", secret)

    assert "/login" in login_page.current_url()
    error = login_page.get_error_text()
    assert error
    assert secret not in error
    assert secret not in login_page.current_url()
    assert login_page.get_password_type() == "password"
