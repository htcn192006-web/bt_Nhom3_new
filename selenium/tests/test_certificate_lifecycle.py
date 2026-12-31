from config import settings
from pages.login_page import LoginPage
from pages.certificate_page import CertificatePage


def login_as(driver, username, password):
    # Nếu đang đăng nhập sẵn (không ở /login) thì xóa cookie phiên để về trạng thái khách
    if "/login" not in driver.current_url:
        driver.delete_all_cookies()

    login_page = LoginPage(driver)
    login_page.open_login()
    login_page.login(username, password)



def test_ce_tc01_guest_cannot_access_certificates(driver):
    # Arrange & Act
    cert_page = CertificatePage(driver)
    cert_page.open()

    # Assert
    assert "/login" in driver.current_url


def test_ce_tc02_valid_submit_creates_pending(driver):
    # Arrange
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()

    # Act
    cert_page.fill_request_form(
        cert_type="enrollment",
        purpose="personal_file",
        quantity=1,
        email=f"{settings.STUDENT_USERNAME}@stl.test",
        delivery="office",
        confirm=True,
    )
    cert_page.submit_request()

    # Assert
    assert "CERT_REQUEST_CREATED" in cert_page.get_page_text()
    rows = cert_page.get_history_rows()
    assert len(rows) > 0
    assert rows[0].get_attribute("data-status") == "pending"


def test_ce_tc03_reset_form_does_not_change_history(driver):
    # Arrange
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()
    initial_count = len(cert_page.get_history_rows())

    # Act
    cert_page.fill_request_form(
        cert_type="transcript",
        purpose="employment",
        quantity=2,
        email=f"{settings.STUDENT_USERNAME}@stl.test",
        delivery="email",
        confirm=True,
    )
    cert_page.reset_form()

    # Assert
    assert len(cert_page.get_history_rows()) == initial_count


def test_ce_tc04_duplicate_pending_same_type_rejected(driver):
    # Arrange: đã có 1 yêu cầu pending loại enrollment từ TC02
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()

    # Act
    cert_page.fill_request_form(
        cert_type="enrollment",
        purpose="personal_file",
        quantity=1,
        email=f"{settings.STUDENT_USERNAME}@stl.test",
        delivery="office",
        confirm=True,
    )
    cert_page.submit_request()

    # Assert
    assert "CERT_REQUEST_DUPLICATE" in cert_page.get_page_text()


def test_ce_tc05_history_sorted_newest_first(driver):
    # Arrange
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()

    # Act
    ids = cert_page.get_history_ids()

    # Assert: mới nhất trước theo created_at giảm dần rồi id giảm dần
    assert ids == sorted(ids, reverse=True)


def test_ce_tc06_cancel_dismiss_keeps_pending(driver):
    # Arrange
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()
    target_id = cert_page.get_first_pending_request_id()
    assert target_id is not None

    # Act
    cert_page.open_cancel_dialog(target_id)
    cert_page.dismiss_cancel()

    # Assert
    assert cert_page.get_status_by_id(target_id) == "pending"


def test_ce_tc07_cancel_confirm_and_resubmit(driver):
    # Arrange
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()
    target_id = cert_page.get_first_pending_request_id()
    assert target_id is not None

    # Act 1: Hủy yêu cầu pending
    cert_page.open_cancel_dialog(target_id)
    cert_page.confirm_cancel()

    # Assert 1
    assert "CERT_REQUEST_CANCELLED" in cert_page.get_page_text()
    assert cert_page.get_status_by_id(target_id) == "cancelled"

    # Act 2: Đăng ký lại cùng loại giấy
    cert_page.fill_request_form(
        cert_type="enrollment",
        purpose="personal_file",
        quantity=1,
        email=f"{settings.STUDENT_USERNAME}@stl.test",
        delivery="office",
        confirm=True,
    )
    cert_page.submit_request()

    # Assert 2
    assert "CERT_REQUEST_CREATED" in cert_page.get_page_text()


def test_ce_tc09_other_student_history_isolated(driver):
    # Arrange: lấy danh sách ID của tài khoản 1
    login_as(driver, settings.STUDENT_USERNAME, settings.STUDENT_PASSWORD)
    cert_page = CertificatePage(driver)
    cert_page.open()
    sv1_ids = cert_page.get_history_ids()
    assert len(sv1_ids) > 0

    # Act: đăng nhập tài khoản 2
    cert_page.logout()
    login_as(driver, settings.SECOND_STUDENT_USERNAME, settings.SECOND_STUDENT_PASSWORD)
    cert_page.open()
    sv2_ids = cert_page.get_history_ids()

    # Assert: GN03 - không có ID nào của sv1 xuất hiện trong lịch sử sv2
    assert set(sv1_ids).isdisjoint(set(sv2_ids))