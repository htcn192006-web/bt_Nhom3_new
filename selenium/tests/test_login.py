from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config.settings import (
    DASHBOARD_URL,
    HEADLESS,
    STUDENT_EMAIL,
    STUDENT_PASSWORD,
    STUDENT_USERNAME,
    TIMEOUT,
)
from pages.login_page import LoginPage


@pytest.fixture
def login_page(driver):
    page = LoginPage(driver)
    page.open_login()
    return page


@pytest.mark.case_id("LG01")
@pytest.mark.parametrize(
    ("username", "expected"),
    [
        ("", "Vui lòng nhập thông tin username"),
        ("u" * 51, "Username có nhiều nhất 50 ký tự"),
    ],
    ids=["required", "over-50"],
)
def test_LG01_username_or_email_is_required_and_limited(login_page, username, expected):
    login_page.enter_username(username)
    login_page.enter_password("not-a-real-password")
    login_page.click_login()

    assert login_page.get_error_text() == expected
    assert "/login" in login_page.current_url()


@pytest.mark.case_id("LG02")
@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("", "Vui lòng nhập thông tin password"),
        ("p" * 51, "Password có nhiều nhất 50 ký tự"),
    ],
    ids=["required", "over-50"],
)
def test_LG02_password_is_required_and_limited(login_page, password, expected):
    login_page.enter_username("qa-student-001")
    login_page.enter_password(password)
    login_page.click_login()

    assert login_page.get_error_text() == expected
    assert "/login" in login_page.current_url()


@pytest.mark.case_id("LG03")
@pytest.mark.parametrize(
    ("username", "password", "expected"),
    [
        ("", "not-a-real-password", "Vui lòng nhập thông tin username"),
        ("u" * 51, "not-a-real-password", "Username có nhiều nhất 50 ký tự"),
        ("qa-student-001", "", "Vui lòng nhập thông tin password"),
        ("qa-student-001", "p" * 51, "Password có nhiều nhất 50 ký tự"),
    ],
    ids=["missing-username", "long-username", "missing-password", "long-password"],
)
def test_LG03_invalid_input_shows_the_matching_login_error(login_page, username, password, expected):
    login_page.login(username, password)

    alert = login_page.find_visible("errors")
    assert alert.get_attribute("role") == "alert"
    assert alert.text == expected
    assert "/login" in login_page.current_url()


@pytest.mark.case_id("LG04")
@pytest.mark.parametrize("identity_kind", ["username", "email"])
@pytest.mark.parametrize("submit_method", ["button", "enter"])
def test_LG04_valid_student_credentials_create_session_and_open_dashboard(
    driver, identity_kind, submit_method
):
    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Configure the synthetic Selenium student account first")
    if identity_kind == "email" and not STUDENT_EMAIL:
        pytest.skip("Configure the synthetic student email first")

    identity = STUDENT_USERNAME if identity_kind == "username" else STUDENT_EMAIL
    page = LoginPage(driver)
    page.open_login()
    page.enter_username(identity)
    page.enter_password(STUDENT_PASSWORD)
    if submit_method == "enter":
        page.submit_with_enter()
    else:
        page.click_login()

    assert page.is_dashboard()


@pytest.mark.case_id("LG05")
@pytest.mark.parametrize(
    ("identity_kind", "password"),
    [
        ("unknown", "not-a-real-password"),
        ("username", "wrong-synthetic-password"),
    ],
    ids=["unknown-identity", "wrong-password"],
)
def test_LG05_unknown_identity_and_wrong_password_use_the_same_message(
    login_page, identity_kind, password
):
    if identity_kind == "username" and not STUDENT_USERNAME:
        pytest.skip("Configure the synthetic student account first")

    identity = "unknown-user@selenium.test" if identity_kind == "unknown" else STUDENT_USERNAME
    login_page.login(identity, password)

    assert login_page.get_error_text() == "Thông tin đăng nhập không hợp lệ."
    assert "/login" in login_page.current_url()


@pytest.mark.case_id("LG06")
def test_LG06_remember_cookie_restores_session_after_browser_restart(tmp_path):
    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Configure the synthetic Selenium student account first")

    profile = str(Path(tmp_path) / "selenium-remember-profile")

    def open_profile():
        options = Options()
        options.add_argument(f"--user-data-dir={profile}")
        options.add_argument("--disable-notifications")
        options.add_argument("--headless=new" if HEADLESS else "--start-maximized")
        browser = webdriver.Chrome(options=options)
        browser.implicitly_wait(0)
        browser.set_page_load_timeout(TIMEOUT)
        return browser

    first_browser = open_profile()
    try:
        page = LoginPage(first_browser)
        page.open_login()
        page.enable_remember_me()
        page.login(STUDENT_USERNAME, STUDENT_PASSWORD)
        assert page.is_dashboard()
    finally:
        first_browser.quit()

    reopened_browser = open_profile()
    try:
        reopened_browser.get(DASHBOARD_URL)
        assert reopened_browser.current_url.rstrip("/") == DASHBOARD_URL.rstrip("/")
    finally:
        reopened_browser.quit()


@pytest.mark.case_id("LG07")
def test_LG07_password_is_masked_and_never_echoed(login_page):
    secret = "not-a-real-password-qa-check"
    login_page.login("unknown-user@selenium.test", secret)

    error = login_page.find_visible("errors")
    assert login_page.get_password_type() == "password"
    assert secret not in error.text
    assert secret not in login_page.current_url()
    assert secret not in login_page.driver.page_source
