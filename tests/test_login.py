
import json
import pytest
from pathlib import Path
from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


# ============================================================
# 1. CẤU HÌNH CHUNG
# Phạm vi kiểm thử: LG01, LG02, LG03
# ============================================================

TIMEOUT = 10

DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data_tests"
    / "login_accounts.json"
)

MSG_USERNAME_REQUIRED = "Vui lòng nhập thông tin username"
MSG_PASSWORD_REQUIRED = "Vui lòng nhập thông tin password"
MSG_USERNAME_MAX = "Username có nhiều nhất 50 ký tự"
MSG_PASSWORD_MAX = "Password có nhiều nhất 50 ký tự"


# ============================================================
# 2. ĐỌC TÀI KHOẢN KIỂM THỬ
# ============================================================

def load_account():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        accounts = json.load(file)["accounts"]

    account = next(
        (
            item for item in accounts
            if item["username"] == "sv001"
        ),
        None
    )

    if account is None:
        raise ValueError(
            "Không tìm thấy tài khoản sv001 trong login_accounts.json"
        )

    return account


ACCOUNT = load_account()


# ============================================================
# 3. HIỂN THỊ TIẾN TRÌNH KIỂM THỬ
# ============================================================

@pytest.fixture(autouse=True)
def show_test_progress(request):
    test_name = request.node.name
    description = request.node.obj.__doc__ or ""

    print("\n")
    print("=" * 70)
    print(f"BAT DAU KIEM THU: {test_name}")
    print(f"NOI DUNG: {description.strip()}")
    print("=" * 70)

    yield

    print(f"\nKET THUC KIEM THU: {test_name}")
    print("=" * 70)


# ============================================================
# 4. CÁC HÀM HỖ TRỢ
# ============================================================

def page_text(driver):
    """Lấy nội dung văn bản trên giao diện."""
    return driver.find_element(
        By.TAG_NAME,
        "body"
    ).text


def assert_error_visible(login_page, expected_message):
    """Chờ và kiểm tra thông báo lỗi mong đợi."""

    try:
        WebDriverWait(
            login_page.driver,
            TIMEOUT
        ).until(
            lambda driver: expected_message in page_text(driver)
        )

    except Exception as error:
        raise AssertionError(
            f"Không tìm thấy thông báo: {expected_message}\n"
            f"Nội dung thực tế:\n{page_text(login_page.driver)}"
        ) from error


def assert_not_dashboard(login_page):
    """Kiểm tra không chuyển đến Dashboard khi dữ liệu không hợp lệ."""

    current_url = login_page.current_url()
    current_path = urlparse(current_url).path.rstrip("/").lower()

    assert current_path != "/dashboard", (
        "Dữ liệu không hợp lệ nhưng hệ thống đã chuyển đến Dashboard.\n"
        f"URL thực tế: {current_url}"
    )


def enter_51_characters(login_page, field_name, value):
    """
    Đưa 51 ký tự vào ô nhập để kiểm tra validation của ứng dụng.

    Chỉ thay đổi DOM trong phiên trình duyệt kiểm thử,
    không chỉnh sửa mã nguồn ứng dụng.
    """

    if field_name == "username":
        element = login_page.get_username_element()

    elif field_name == "password":
        element = login_page.get_password_element()

    else:
        raise ValueError("Tên trường không hợp lệ.")

    login_page.driver.execute_script(
        """
        const element = arguments[0];
        const value = arguments[1];

        element.removeAttribute('maxlength');
        element.focus();
        element.value = value;

        element.dispatchEvent(
            new Event('input', { bubbles: true })
        );

        element.dispatchEvent(
            new Event('change', { bubbles: true })
        );
        """,
        element,
        value
    )

    actual_value = element.get_attribute("value")

    assert actual_value == value, (
        f"Không nhập đủ 51 ký tự vào trường {field_name}."
    )


# ============================================================
# 5. KIỂM THỬ LG01
# USERNAME/EMAIL BẮT BUỘC VÀ KHÔNG QUÁ 50 KÝ TỰ
# ============================================================

def test_LG01_username_required(login_page):
    """
    LG01 - Username/email để trống.
    Mong đợi: hiển thị thông báo bắt buộc nhập.
    """

    login_page.enter_username("")
    login_page.enter_password(ACCOUNT["password"])
    login_page.click_login()

    assert_error_visible(
        login_page,
        MSG_USERNAME_REQUIRED
    )

    assert_not_dashboard(login_page)


def test_LG01_username_exactly_50_characters(login_page):
    """
    LG01 - Username có đúng 50 ký tự.
    Mong đợi: ô nhập nhận đủ 50 ký tự.
    """

    username = "a" * 50

    login_page.enter_username(username)

    actual_value = login_page.get_username_element().get_attribute(
        "value"
    )

    assert actual_value == username, (
        f"Username thực tế có {len(actual_value)} ký tự, "
        "mong đợi 50 ký tự."
    )


def test_LG01_username_exceeds_50_characters(login_page):
    """
    LG01, LG03 - Username có 51 ký tự.
    Mong đợi: hiển thị lỗi vượt giới hạn,
    không chuyển đến Dashboard.
    """

    username = "a" * 51

    enter_51_characters(
        login_page,
        "username",
        username
    )

    login_page.enter_password(ACCOUNT["password"])
    login_page.click_login()

    assert_error_visible(
        login_page,
        MSG_USERNAME_MAX
    )

    assert_not_dashboard(login_page)


# ============================================================
# 6. KIỂM THỬ LG02
# PASSWORD BẮT BUỘC VÀ KHÔNG QUÁ 50 KÝ TỰ
# ============================================================

def test_LG02_password_required(login_page):
    """
    LG02 - Password để trống.
    Mong đợi: hiển thị thông báo bắt buộc nhập.
    """

    login_page.enter_username(ACCOUNT["username"])
    login_page.enter_password("")
    login_page.click_login()

    assert_error_visible(
        login_page,
        MSG_PASSWORD_REQUIRED
    )

    assert_not_dashboard(login_page)


def test_LG02_password_exactly_50_characters(login_page):
    """
    LG02 - Password có đúng 50 ký tự.
    Mong đợi: ô nhập nhận đủ 50 ký tự.
    """

    password = "a" * 50

    login_page.enter_password(password)

    actual_value = login_page.get_password_element().get_attribute(
        "value"
    )

    assert actual_value == password, (
        f"Password thực tế có {len(actual_value)} ký tự, "
        "mong đợi 50 ký tự."
    )


def test_LG02_password_exceeds_50_characters(login_page):
    """
    LG02, LG03 - Password có 51 ký tự.
    Mong đợi: hiển thị lỗi vượt giới hạn,
    không chuyển đến Dashboard.
    """

    password = "a" * 51

    login_page.enter_username(ACCOUNT["username"])

    enter_51_characters(
        login_page,
        "password",
        password
    )

    login_page.click_login()

    assert_error_visible(
        login_page,
        MSG_PASSWORD_MAX
    )

    assert_not_dashboard(login_page)


# ============================================================
# 7. KIỂM THỬ KẾT HỢP LG01, LG02, LG03
# ============================================================

def test_LG03_both_username_and_password_empty(login_page):
    """
    LG01, LG02, LG03 - Cả Username và Password đều để trống.

    Mong đợi:
    - Hệ thống không xác thực.
    - Hiển thị ít nhất một thông báo bắt buộc nhập.
    - Không chuyển đến Dashboard.

    SRS không quy định hai thông báo phải xuất hiện đồng thời.
    Hai trường hợp riêng đã kiểm tra chính xác từng thông báo.
    """

    login_page.enter_username("")
    login_page.enter_password("")
    login_page.click_login()

    WebDriverWait(
        login_page.driver,
        TIMEOUT
    ).until(
        lambda driver: (
            MSG_USERNAME_REQUIRED in page_text(driver)
            or MSG_PASSWORD_REQUIRED in page_text(driver)
        )
    )

    actual_text = page_text(login_page.driver)

    assert (
        MSG_USERNAME_REQUIRED in actual_text
        or MSG_PASSWORD_REQUIRED in actual_text
    ), (
        "Hai trường đều rỗng nhưng không có thông báo bắt buộc nhập.\n"
        f"Nội dung thực tế:\n{actual_text}"
    )

    assert_not_dashboard(login_page)


def test_LG03_both_fields_exceed_50_characters(login_page):
    """
    LG01, LG02, LG03 - Cả Username và Password đều có 51 ký tự.

    Mong đợi:
    - Không xác thực dữ liệu.
    - Hiển thị thông báo lỗi tương ứng.
    - Không chuyển đến Dashboard.
    """

    username = "a" * 51
    password = "a" * 51

    enter_51_characters(
        login_page,
        "username",
        username
    )

    enter_51_characters(
        login_page,
        "password",
        password
    )

    login_page.click_login()

    actual_text = page_text(login_page.driver)

    has_username_error = MSG_USERNAME_MAX in actual_text
    has_password_error = MSG_PASSWORD_MAX in actual_text

    assert has_username_error or has_password_error, (
        "Cả hai trường đều vượt 50 ký tự nhưng không hiển thị "
        "thông báo lỗi tương ứng.\n"
        f"Nội dung thực tế:\n{actual_text}"
    )

    assert_not_dashboard(login_page)
