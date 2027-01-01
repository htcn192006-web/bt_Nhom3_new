import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from config.locators import CERTIFICATE
from config.settings import BASE_URL, STUDENT_PASSWORD, STUDENT_USERNAME
from pages.certificate_page import CertificatePage
from pages.login_page import LoginPage


def _require_student_account():
    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Configure the synthetic Selenium student account first")


def _fill_valid_form(page, certificate_type, purpose="personal_file", quantity="1"):
    Select(page.find_visible("type")).select_by_value(certificate_type)
    Select(page.find_visible("purpose")).select_by_value(purpose)
    page.find_visible("quantity").clear()
    page.find_visible("quantity").send_keys(quantity)
    page.find_visible("email").clear()
    page.find_visible("email").send_keys("qa-student-001@selenium.test")
    page.driver.find_element(By.CSS_SELECTOR, "input[name='delivery_method'][value='email']").click()
    page.find_visible("confirmation").click()


@pytest.fixture
def authenticated_certificate_page(driver):
    _require_student_account()
    login = LoginPage(driver)
    login.open_login()
    login.login(STUDENT_USERNAME, STUDENT_PASSWORD)
    assert login.is_dashboard(), "Configured synthetic account could not sign in"

    page = CertificatePage(driver)
    page.open_certificate()
    return page


@pytest.mark.case_id("CE01")
def test_CE01_student_can_open_certificate_form_and_history(authenticated_certificate_page):
    page = authenticated_certificate_page

    assert page.current_url().rstrip("/").endswith("/certificates")
    assert page.find_visible("form").is_displayed()
    assert page.find_visible("history").is_displayed()
    certificate_types = Select(page.find_visible("type"))
    purposes = Select(page.find_visible("purpose"))
    assert [option.get_attribute("value") for option in certificate_types.options] == [
        "",
        "enrollment",
        "transcript",
        "tuition",
    ]
    assert [option.get_attribute("value") for option in purposes.options] == [
        "",
        "student_loan",
        "personal_file",
        "employment",
        "other",
    ]


@pytest.mark.case_id("CE02")
def test_CE02_required_fields_are_reported(authenticated_certificate_page):
    page = authenticated_certificate_page
    page.find_visible("email").clear()
    page.click_submit()

    for key in (
        "certificate-type-error",
        "purpose-error",
        "quantity-error",
        "contact-email-error",
        "delivery-method-error",
        "confirm-information-error",
    ):
        assert page.find_visible((By.CSS_SELECTOR, f"[data-testid='{key}']")).is_displayed()

    assert not page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["success"])


@pytest.mark.case_id("CE03")
@pytest.mark.parametrize("quantity", ["0", "1.5", "6"])
def test_CE03_quantity_outside_one_to_five_is_rejected(authenticated_certificate_page, quantity):
    page = authenticated_certificate_page
    _fill_valid_form(page, "tuition", quantity=quantity)
    page.click_submit()

    error = page.find_visible((By.CSS_SELECTOR, "[data-testid='quantity-error']"))
    assert "1 đến 5" in error.text


@pytest.mark.case_id("CE04")
def test_CE04_invalid_contact_email_is_rejected(authenticated_certificate_page):
    page = authenticated_certificate_page
    _fill_valid_form(page, "tuition")
    email = page.find_visible("email")
    email.clear()
    email.send_keys("not-an-email")
    page.click_submit()

    error = page.find_visible((By.CSS_SELECTOR, "[data-testid='contact-email-error']"))
    assert "định dạng" in error.text


@pytest.mark.case_id("CE05")
@pytest.mark.parametrize(
    "other_purpose",
    ["123456789", "x" * 501],
    ids=["below-minimum", "above-maximum"],
)
def test_CE05_other_purpose_must_be_between_ten_and_five_hundred_characters(
    authenticated_certificate_page, other_purpose
):
    page = authenticated_certificate_page
    Select(page.find_visible("purpose")).select_by_value("other")
    other_purpose_input = page.find_visible("other_purpose")
    assert other_purpose_input.is_enabled()
    other_purpose_input.send_keys(other_purpose)
    _fill_valid_form(page, "tuition", purpose="other")
    page.click_submit()

    error = page.find_visible((By.CSS_SELECTOR, "[data-testid='other-purpose-error']"))
    assert "10 đến 500" in error.text


@pytest.mark.case_id("CE06")
def test_CE06_valid_request_is_saved_in_history(authenticated_certificate_page):
    page = authenticated_certificate_page
    _fill_valid_form(page, "tuition")
    page.click_submit()

    success = page.find_visible("success")
    assert success.get_attribute("data-code") == "CERT_REQUEST_CREATED"
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-status='pending']",
    )
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-code']").text.startswith("CERT-")
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-quantity']").text == "1"


@pytest.mark.case_id("CE07")
def test_CE07_duplicate_pending_certificate_type_is_rejected(authenticated_certificate_page):
    page = authenticated_certificate_page
    _fill_valid_form(page, "enrollment")
    page.click_submit()

    error = page.find_visible("error")
    assert error.get_attribute("data-code") == "CERT_REQUEST_DUPLICATE"


@pytest.mark.case_id("GN01")
def test_GN01_guest_is_redirected_from_certificate_requests(driver):
    driver.get(f"{BASE_URL}/certificates")

    assert driver.current_url.rstrip("/").endswith("/login")


@pytest.mark.case_id("GN02")
def test_GN02_student_can_cancel_pending_request_and_keep_history(authenticated_certificate_page):
    page = authenticated_certificate_page
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-PENDING-001']",
    )
    row.find_element(By.CSS_SELECTOR, CERTIFICATE["cancel_button"]).click()
    dialog = page.find_visible("cancel_dialog")
    assert dialog.is_displayed()
    page.find_clickable("cancel_confirm").click()

    cancelled_row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-PENDING-001']",
    )
    assert cancelled_row.get_attribute("data-status") == "cancelled"
    assert not cancelled_row.find_elements(By.CSS_SELECTOR, CERTIFICATE["cancel_button"])


@pytest.mark.case_id("GN03")
def test_GN03_student_history_does_not_include_another_students_requests(driver):
    from config.settings import SECOND_STUDENT_PASSWORD, SECOND_STUDENT_USERNAME

    if not SECOND_STUDENT_USERNAME or not SECOND_STUDENT_PASSWORD:
        pytest.skip("Configure the second synthetic student account first")

    login = LoginPage(driver)
    login.open_login()
    login.login(SECOND_STUDENT_USERNAME, SECOND_STUDENT_PASSWORD)
    assert login.is_dashboard(), "Configured second synthetic account could not sign in"

    page = CertificatePage(driver)
    page.open_certificate()
    assert page.find_visible("empty_history").is_displayed()