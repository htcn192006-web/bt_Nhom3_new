import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from config.locators import CERTIFICATE
from config.settings import (
    BASE_URL,
    DASHBOARD_URL,
    SECOND_STUDENT_PASSWORD,
    SECOND_STUDENT_USERNAME,
    STAFF_PASSWORD,
    STAFF_USERNAME,
    STUDENT_PASSWORD,
    STUDENT_USERNAME,
    THIRD_STUDENT_EMAIL,
    THIRD_STUDENT_PASSWORD,
    THIRD_STUDENT_USERNAME,
    TIMEOUT,
)
from pages.certificate_page import CertificatePage
from pages.login_page import LoginPage


FIELD_ERRORS = {
    "certificate_type": "certificate-type-error",
    "purpose": "purpose-error",
    "other_purpose": "other-purpose-error",
    "quantity": "quantity-error",
    "contact_email": "contact-email-error",
    "delivery_method": "delivery-method-error",
    "confirm_information": "confirm-information-error",
}


def _fill_valid_form(
    page,
    certificate_type="tuition",
    purpose="personal_file",
    other_purpose=None,
    quantity="1",
    email=None,
    delivery="email",
    confirm=True,
):
    Select(page.find_visible("type")).select_by_value(certificate_type)
    Select(page.find_visible("purpose")).select_by_value(purpose)
    if purpose == "other" and other_purpose is not None:
        page.find_visible("other_purpose").send_keys(other_purpose)
    quantity_input = page.find_visible("quantity")
    quantity_input.clear()
    if quantity is not None:
        quantity_input.send_keys(quantity)
    email_input = page.find_visible("email")
    if email is not None:
        email_input.clear()
        email_input.send_keys(email)
    page.driver.find_element(
        By.CSS_SELECTOR,
        f"input[name='delivery_method'][value='{delivery}']",
    ).click()
    if confirm:
        page.find_visible("confirmation").click()


def _login(driver, username, password):
    page = LoginPage(driver)
    page.open_login()
    page.login(username, password)
    assert page.is_dashboard(), f"Configured synthetic account {username} could not sign in"
    return page


def _require_student_account():
    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Configure the first synthetic Selenium student account")


def _require_third_student_account():
    if not THIRD_STUDENT_USERNAME or not THIRD_STUDENT_PASSWORD:
        pytest.skip("Configure the third synthetic Selenium student account")


def _require_staff_account():
    if not STAFF_USERNAME or not STAFF_PASSWORD:
        pytest.skip("Configure the synthetic non-student account")


@pytest.fixture
def authenticated_certificate_page(driver):
    _require_student_account()
    _login(driver, STUDENT_USERNAME, STUDENT_PASSWORD)
    page = CertificatePage(driver)
    page.open_certificate()
    return page


@pytest.fixture
def isolated_certificate_page(driver):
    _require_third_student_account()
    _login(driver, THIRD_STUDENT_USERNAME, THIRD_STUDENT_PASSWORD)
    page = CertificatePage(driver)
    page.open_certificate()
    return page


def _set_select_value(page, key, value):
    element = page.find_visible(key)
    page.driver.execute_script(
        """
        const select = arguments[0];
        const value = arguments[1];
        if (![...select.options].some((option) => option.value === value)) {
            select.add(new Option(value, value));
        }
        select.value = value;
        select.dispatchEvent(new Event('change', { bubbles: true }));
        """,
        element,
        value,
    )


def _set_invalid_value(page, field, value):
    if field == "certificate_type":
        _set_select_value(page, "type", value)
    elif field == "purpose":
        _set_select_value(page, "purpose", value)
    elif field == "other_purpose":
        _set_select_value(page, "purpose", "other")
        if value != "missing":
            page.find_visible("other_purpose").send_keys(value)
    elif field == "quantity":
        element = page.find_visible("quantity")
        element.clear()
        if value is not None:
            element.send_keys(value)
    elif field == "contact_email":
        element = page.find_visible("email")
        element.clear()
        if value is not None:
            element.send_keys(value)
    elif field == "delivery_method":
        if value == "missing":
            page.driver.execute_script(
                "document.querySelectorAll(\"input[name='delivery_method']\")"
                ".forEach((radio) => { radio.checked = false; });"
            )
        else:
            page.driver.execute_script(
                """
                const input = document.createElement('input');
                input.type = 'radio';
                input.name = 'delivery_method';
                input.value = arguments[0];
                input.checked = true;
                document.querySelector('#certificate-request-form').append(input);
                """,
                value,
            )
    elif field == "confirm_information":
        page.find_visible("confirmation").click()


@pytest.mark.case_id("CE01")
def test_CE01_only_authenticated_students_can_view_and_submit(driver):
    _require_staff_account()
    driver.get(f"{BASE_URL}/certificates")
    assert driver.current_url.rstrip("/").endswith("/login")

    _login(driver, STAFF_USERNAME, STAFF_PASSWORD)
    driver.get(DASHBOARD_URL)
    statuses = driver.execute_async_script(
        """
        const done = arguments[arguments.length - 1];
        const token = document.querySelector('meta[name="csrf-token"]').content;
        Promise.all([
            fetch(arguments[0] + '/certificates', { credentials: 'same-origin' })
                .then((response) => response.status),
            fetch(arguments[0] + '/certificates', {
                method: 'POST',
                credentials: 'same-origin',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRF-TOKEN': token,
                },
                body: new URLSearchParams({ _token: token, student_id: '999999' }),
            }).then((response) => response.status),
        ]).then(done).catch(() => done([]));
        """,
        BASE_URL,
    )
    assert statuses == [403, 403]


@pytest.mark.case_id("CE02")
def test_CE02_initial_form_state_and_allowed_values_match_srs(
    authenticated_certificate_page,
):
    page = authenticated_certificate_page
    assert [
        option.get_attribute("value")
        for option in Select(page.find_visible("type")).options
    ] == ["", "enrollment", "transcript", "tuition"]
    assert [
        option.get_attribute("value")
        for option in Select(page.find_visible("purpose")).options
    ] == ["", "student_loan", "personal_file", "employment", "other"]
    assert [
        option.get_attribute("value")
        for option in page.driver.find_elements(
            By.CSS_SELECTOR,
            CERTIFICATE["delivery"],
        )
    ] == ["office", "email"]
    assert Select(page.find_visible("type")).first_selected_option.get_attribute("value") == ""
    assert Select(page.find_visible("purpose")).first_selected_option.get_attribute("value") == ""
    assert page.find_visible("quantity").get_attribute("value") == ""
    assert not page.driver.find_element(By.ID, "delivery-office").is_selected()
    assert not page.driver.find_element(By.ID, "delivery-email").is_selected()
    assert not page.find_visible("confirmation").is_selected()
    other_input = page.driver.find_element(By.ID, "other-purpose")
    assert not other_input.is_enabled()
    assert other_input.get_attribute("value") == ""


@pytest.mark.case_id("CE02")
@pytest.mark.case_id("CE03")
@pytest.mark.parametrize(
    ("field", "value", "expected_code"),
    [
        ("certificate_type", "", "CERT_TYPE_REQUIRED"),
        ("certificate_type", "invalid-type", "CERT_TYPE_INVALID"),
        ("purpose", "", "CERT_PURPOSE_REQUIRED"),
        ("purpose", "invalid-purpose", "CERT_PURPOSE_INVALID"),
        ("other_purpose", "missing", "CERT_OTHER_PURPOSE_REQUIRED"),
        ("other_purpose", "đ" * 9, "CERT_OTHER_PURPOSE_LENGTH"),
        ("other_purpose", "đ" * 501, "CERT_OTHER_PURPOSE_LENGTH"),
        ("quantity", None, "CERT_QUANTITY_REQUIRED"),
        ("quantity", "0", "CERT_QUANTITY_INVALID"),
        ("quantity", "1.5", "CERT_QUANTITY_INVALID"),
        ("quantity", "6", "CERT_QUANTITY_INVALID"),
        ("contact_email", None, "CERT_EMAIL_REQUIRED"),
        ("contact_email", "not-an-email", "CERT_EMAIL_INVALID"),
        ("delivery_method", "missing", "CERT_DELIVERY_REQUIRED"),
        ("delivery_method", "invalid-delivery", "CERT_DELIVERY_INVALID"),
        ("confirm_information", "missing", "CERT_CONFIRM_REQUIRED"),
    ],
    ids=[
        "type-required",
        "type-invalid",
        "purpose-required",
        "purpose-invalid",
        "other-purpose-required",
        "other-purpose-under-10-unicode",
        "other-purpose-over-500-unicode",
        "quantity-required",
        "quantity-zero",
        "quantity-fraction",
        "quantity-six",
        "email-required",
        "email-invalid",
        "delivery-required",
        "delivery-invalid",
        "confirmation-required",
    ],
)
def test_CE02_each_invalid_field_returns_its_srs_error_code(
    authenticated_certificate_page, field, value, expected_code
):
    page = authenticated_certificate_page
    rows_before = len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"]))
    _fill_valid_form(page)
    _set_invalid_value(page, field, value)
    page.click_submit()

    error = page.find_visible(
        (By.CSS_SELECTOR, f"[data-testid='{FIELD_ERRORS[field]}']")
    )
    assert error.get_attribute("data-code") == expected_code
    assert error.get_attribute("role") == "alert"
    assert not page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["success"])
    assert len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"])) == rows_before


@pytest.mark.case_id("CE02")
def test_CE02_valid_values_are_retained_on_error_other_purpose_is_cleared_when_deselected(
    authenticated_certificate_page,
):
    page = authenticated_certificate_page
    text = "đ" * 9
    _fill_valid_form(
        page,
        purpose="other",
        other_purpose=text,
        quantity="3",
        delivery="office",
    )
    page.click_submit()

    assert page.find_visible("type").get_attribute("value") == "tuition"
    assert Select(page.find_visible("purpose")).first_selected_option.get_attribute("value") == "other"
    assert page.find_visible("other_purpose").get_attribute("value") == text
    assert page.find_visible("quantity").get_attribute("value") == "3"
    assert page.find_visible("email").get_attribute("value") == "qa-student-001@selenium.test"
    assert page.driver.find_element(By.ID, "delivery-office").is_selected()
    assert page.find_visible("confirmation").is_selected()
    error = page.find_visible(
        (By.CSS_SELECTOR, "[data-testid='other-purpose-error']")
    )
    assert error.get_attribute("data-code") == "CERT_OTHER_PURPOSE_LENGTH"

    Select(page.find_visible("purpose")).select_by_value("personal_file")
    other_field = page.driver.find_element(By.ID, "other-purpose-field")
    assert not other_field.is_displayed()
    other_input = page.driver.find_element(By.ID, "other-purpose")
    assert not other_input.is_enabled()
    assert other_input.get_attribute("value") == ""


@pytest.mark.case_id("CE02")
def test_CE02_reset_restores_form_defaults_without_changing_history(authenticated_certificate_page):
    page = authenticated_certificate_page
    history_count = len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"]))
    _fill_valid_form(
        page,
        purpose="other",
        other_purpose="mục đích kiểm thử",
        quantity="4",
        delivery="office",
    )
    page.click_reset()

    WebDriverWait(page.driver, TIMEOUT).until(
        lambda driver: not driver.find_element(By.ID, "other-purpose-field").is_displayed()
    )
    assert Select(page.find_visible("type")).first_selected_option.get_attribute("value") == ""
    assert Select(page.find_visible("purpose")).first_selected_option.get_attribute("value") == ""
    assert page.find_visible("quantity").get_attribute("value") == ""
    assert page.find_visible("email").get_attribute("value") == "qa-student-001@selenium.test"
    assert not page.driver.find_element(By.ID, "delivery-office").is_selected()
    assert not page.driver.find_element(By.ID, "delivery-email").is_selected()
    assert not page.find_visible("confirmation").is_selected()
    assert page.driver.find_element(By.ID, "other-purpose").get_attribute("value") == ""
    assert len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"])) == history_count


@pytest.mark.case_id("CE03")
def test_CE03_valid_request_uses_session_student_and_shows_created_status(isolated_certificate_page):
    page = isolated_certificate_page
    rows_before = len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"]))
    other_text = "đ" * 10
    _fill_valid_form(
        page,
        purpose="other",
        other_purpose=f"  {other_text}  ",
        quantity="2",
        delivery="office",
    )
    page.driver.execute_script(
        """
        const spoof = document.createElement('input');
        spoof.type = 'hidden';
        spoof.name = 'student_id';
        spoof.value = '999999';
        document.querySelector('#certificate-request-form').append(spoof);
        """
    )
    page.click_submit()

    success = page.find_visible("success")
    assert success.get_attribute("data-code") == "CERT_REQUEST_CREATED"
    assert page.current_url().rstrip("/").endswith("/certificates")
    assert page.find_visible("student_code").get_attribute("value") == "QA-SV-003"
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-status='pending']",
    )
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-certificate-type']").text == "Giấy xác nhận học phí"
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-purpose']").text == other_text
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-quantity']").text == "2"
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-contact-email']").text == (
        THIRD_STUDENT_EMAIL or "qa-student-003@selenium.test"
    )
    assert row.find_element(By.CSS_SELECTOR, "[data-testid='request-delivery-method']").text == "Nhận trực tiếp tại phòng công tác sinh viên"
    assert row.get_attribute("data-status") == "pending"
    assert len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"])) == rows_before + 1


@pytest.mark.case_id("CE03")
def test_CE03_accepts_maximum_quantity_and_other_purpose_length(isolated_certificate_page):
    page = isolated_certificate_page
    rows_before = len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"]))
    max_length_text = "đ" * 500
    _fill_valid_form(
        page,
        certificate_type="transcript",
        purpose="other",
        other_purpose=max_length_text,
        quantity="5",
    )
    page.click_submit()

    assert page.find_visible("success").get_attribute("data-code") == "CERT_REQUEST_CREATED"
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-status='pending']",
    )
    assert row.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-certificate-type']",
    ).text == "Giấy xác nhận kết quả học tập"
    assert row.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-purpose']",
    ).text == max_length_text
    assert row.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-quantity']",
    ).text == "5"
    assert len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"])) == rows_before + 1


@pytest.mark.case_id("CE04")
def test_CE04_duplicate_pending_type_is_rejected(authenticated_certificate_page):
    page = authenticated_certificate_page
    rows_before = len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"]))
    _fill_valid_form(page, "enrollment")
    page.click_submit()

    error = page.find_visible("error")
    assert error.get_attribute("data-code") == "CERT_REQUEST_DUPLICATE"
    assert len(page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"])) == rows_before


@pytest.mark.case_id("CE05")
def test_CE05_history_shows_required_fields_and_sorts_newest_first(authenticated_certificate_page):
    page = authenticated_certificate_page
    headers = [
        cell.text
        for cell in page.driver.find_elements(
            By.CSS_SELECTOR,
            "[data-testid='request-history-table'] thead th",
        )
    ]
    assert headers[:8] == [
        "Mã yêu cầu",
        "Loại giấy",
        "Mục đích",
        "Số bản",
        "Email liên hệ",
        "Hình thức nhận",
        "Ngày đăng ký",
        "Trạng thái",
    ]
    rows = page.driver.find_elements(By.CSS_SELECTOR, CERTIFICATE["row"])
    assert [row.get_attribute("data-request-code") for row in rows] == [
        "SELENIUM-CANCELLED-001",
        "SELENIUM-COMPLETED-001",
        "SELENIUM-PENDING-001",
    ]

    cancelled, completed, pending = rows
    assert cancelled.find_element(By.CSS_SELECTOR, "[data-testid='request-status']").text == "Đã hủy"
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-certificate-type']").text == "Giấy xác nhận đang học tại trường"
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-purpose']").text == "Bổ sung hồ sơ cá nhân"
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-quantity']").text == "1"
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-contact-email']").text == "qa-student-001@selenium.test"
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-delivery-method']").text == "Nhận bản điện tử qua email"
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-created-at']").text
    assert pending.find_element(By.CSS_SELECTOR, "[data-testid='request-status']").text == "Chờ xử lý"
    assert completed.find_element(By.CSS_SELECTOR, "[data-testid='request-status']").text == "Đã hoàn thành"


@pytest.mark.case_id("CE06")
def test_CE06_cancelled_request_remains_in_history_and_can_be_registered_again(
    isolated_certificate_page,
):
    page = isolated_certificate_page
    _fill_valid_form(page, "enrollment")
    page.click_submit()
    created = page.find_visible("success")
    assert created.get_attribute("data-code") == "CERT_REQUEST_CREATED"
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-status='pending']",
    )
    created_code = row.get_attribute("data-request-code")
    row.find_element(By.CSS_SELECTOR, CERTIFICATE["cancel_button"]).click()
    page.find_clickable("cancel_confirm").click()

    cancelled = page.find_visible("success")
    assert cancelled.get_attribute("data-code") == "CERT_REQUEST_CANCELLED"
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        f"[data-testid='request-row'][data-request-code='{created_code}']",
    )
    assert row.get_attribute("data-status") == "cancelled"
    assert not row.find_elements(By.CSS_SELECTOR, CERTIFICATE["cancel_button"])

    _fill_valid_form(page, "enrollment")
    page.click_submit()
    assert page.find_visible("success").get_attribute("data-code") == "CERT_REQUEST_CREATED"
    pending_rows = page.driver.find_elements(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-status='pending']",
    )
    assert pending_rows[0].get_attribute("data-request-code").startswith("CERT-")


def _submit_delete_form(page, action_url):
    token = page.driver.find_element(By.CSS_SELECTOR, "meta[name='csrf-token']").get_attribute("content")
    page.driver.execute_script(
        """
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = arguments[0];
        for (const [name, value] of [['_token', arguments[1]], ['_method', 'DELETE']]) {
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = name;
            input.value = value;
            form.append(input);
        }
        document.body.append(form);
        form.submit();
        """,
        action_url,
        token,
    )


@pytest.mark.case_id("CE07")
def test_CE07_dismissing_cancel_dialog_does_not_change_pending_request(
    authenticated_certificate_page,
):
    page = authenticated_certificate_page
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-PENDING-001']",
    )
    row.find_element(By.CSS_SELECTOR, CERTIFICATE["cancel_button"]).click()
    assert page.find_visible("cancel_dialog").is_displayed()
    page.find_clickable("cancel_dismiss").click()
    WebDriverWait(page.driver, TIMEOUT).until(
        lambda driver: not driver.find_element(
            By.CSS_SELECTOR,
            CERTIFICATE["cancel_dialog"],
        ).is_displayed()
    )

    unchanged = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-PENDING-001']",
    )
    assert unchanged.get_attribute("data-status") == "pending"


@pytest.mark.case_id("CE07")
def test_CE07_cannot_cancel_a_nonpending_request(authenticated_certificate_page):
    page = authenticated_certificate_page
    row = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-COMPLETED-001']",
    )
    assert not row.find_elements(By.CSS_SELECTOR, CERTIFICATE["cancel_button"])
    action_url = f"{BASE_URL}/certificates/{row.get_attribute('data-request-id')}"
    _submit_delete_form(page, action_url)

    error = page.find_visible("error")
    assert error.get_attribute("data-code") == "CERT_CANCEL_NOT_ALLOWED"
    unchanged = page.driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-COMPLETED-001']",
    )
    assert unchanged.get_attribute("data-status") == "completed"


@pytest.mark.case_id("CE07")
def test_CE07_other_student_cannot_cancel_request_and_receives_404(driver):
    _require_student_account()
    if not SECOND_STUDENT_USERNAME or not SECOND_STUDENT_PASSWORD:
        pytest.skip("Configure the second synthetic student account")

    _login(driver, STUDENT_USERNAME, STUDENT_PASSWORD)
    owner_page = CertificatePage(driver)
    owner_page.open_certificate()
    pending = driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-PENDING-001']",
    )
    action_url = pending.find_element(
        By.CSS_SELECTOR,
        CERTIFICATE["cancel_button"],
    ).get_attribute("data-cancel-url")

    driver.find_element(By.CSS_SELECTOR, "form[action$='/logout'] button").click()
    _login(driver, SECOND_STUDENT_USERNAME, SECOND_STUDENT_PASSWORD)
    driver.get(DASHBOARD_URL)
    status = driver.execute_async_script(
        """
        const done = arguments[arguments.length - 1];
        const token = document.querySelector('meta[name="csrf-token"]').content;
        fetch(arguments[0], {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRF-TOKEN': token,
            },
            body: new URLSearchParams({ _token: token, _method: 'DELETE' }),
        }).then((response) => done(response.status)).catch(() => done(-1));
        """,
        action_url,
    )
    assert status == 404

    second_page = CertificatePage(driver)
    second_page.open_certificate()
    assert second_page.find_visible("empty_history").is_displayed()

    driver.find_element(By.CSS_SELECTOR, "form[action$='/logout'] button").click()
    _login(driver, STUDENT_USERNAME, STUDENT_PASSWORD)
    owner_page.open_certificate()
    unchanged = driver.find_element(
        By.CSS_SELECTOR,
        "[data-testid='request-row'][data-request-code='SELENIUM-PENDING-001']",
    )
    assert unchanged.get_attribute("data-status") == "pending"


@pytest.mark.case_id("GN01")
def test_GN01_invalid_form_returns_page_with_clear_field_message(
    authenticated_certificate_page,
):
    page = authenticated_certificate_page
    page.find_visible("email").clear()
    page.click_submit()

    assert page.current_url().rstrip("/").endswith("/certificates")
    assert page.find_visible("certificate-type-error").is_displayed()


@pytest.mark.case_id("GN02")
def test_GN02_user_can_read_validation_notification(authenticated_certificate_page):
    page = authenticated_certificate_page
    page.find_visible("email").clear()
    page.click_submit()

    alert = page.find_visible("certificate-type-error")
    assert alert.get_attribute("role") == "alert"
    assert alert.text.strip()


@pytest.mark.case_id("GN03")
def test_GN03_history_is_scoped_to_the_authenticated_student(driver):
    if not SECOND_STUDENT_USERNAME or not SECOND_STUDENT_PASSWORD:
        pytest.skip("Configure the second synthetic student account")

    _login(driver, SECOND_STUDENT_USERNAME, SECOND_STUDENT_PASSWORD)
    page = CertificatePage(driver)
    page.open_certificate()

    assert page.find_visible("empty_history").is_displayed()
