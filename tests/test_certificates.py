import pytest

from pages.login_page import LoginPage

from pages.certificate_page import CertificatePage

from config.settings import (
    STUDENT_USERNAME,
    STUDENT_PASSWORD
)


@pytest.fixture
def authenticated_certificate_page(driver):

    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Chưa cấu hình tài khoản sinh viên")

    login = LoginPage(driver)

    login.open_login()

    login.login(
        STUDENT_USERNAME,
        STUDENT_PASSWORD
    )

    assert login.is_dashboard()

    certificate = CertificatePage(driver)

    certificate.open_certificate()

    return certificate


def test_authenticated_student_can_open_certificate_page(
    authenticated_certificate_page
):

    assert "/certificates" in (
        authenticated_certificate_page.current_url()
    )