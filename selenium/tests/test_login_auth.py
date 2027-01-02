from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import DASHBOARD_URL, LOGIN_URL, TIMEOUT


# ============================================================
# HÀM HỖ TRỢ BỔ SUNG CHO TC_1 - TC_8
# ============================================================

def find_remember_cookie(driver):
    """Tìm cookie ghi nhớ đăng nhập (nếu có)."""
    for cookie in driver.get_cookies():
        if "remember" in cookie.get("name", "").lower():
            return cookie
    return None


def click_logout(driver, timeout=TIMEOUT):
    """Tìm và nhấn nút/link Đăng xuất trên trang."""
    logout_locators = [
        (By.CSS_SELECTOR, "[data-testid='logout-button']"),
        (By.CSS_SELECTOR, "[data-testid='logout']"),
        (By.CSS_SELECTOR, "a[href*='logout']"),
        (By.XPATH, "//button[contains(., 'Đăng xuất') or contains(., 'Logout')]"),
        (By.XPATH, "//a[contains(., 'Đăng xuất') or contains(., 'Logout')]"),
    ]
    for by, selector in logout_locators:
        elements = driver.find_elements(by, selector)
        for el in elements:
            if el.is_displayed() and el.is_enabled():
                el.click()
                WebDriverWait(driver, timeout).until(
                    lambda d: "/login" in d.current_url.lower()
                )
                return
    raise AssertionError("Không tìm thấy nút hoặc liên kết Đăng xuất.")


def login_with_remember(login_page, username, password):
    """Thực hiện đăng nhập có bật checkbox Ghi nhớ phiên đăng nhập."""
    remember = login_page.get_remember_element()
    if not remember.is_selected():
        remember.click()
    assert remember.is_selected(), "Không thể bật Ghi nhớ phiên đăng nhập."
    login_page.login(username, password)


def _page_text(driver):
    return driver.find_element(By.TAG_NAME, "body").text


def assert_message_visible(driver, message, timeout=TIMEOUT):
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: message in _page_text(d)
        )
    except Exception as error:
        actual_text = _page_text(driver)
        raise AssertionError(
            f"Không tìm thấy thông báo mong đợi: {message}\n"
            f"Nội dung thực tế trên trang:\n{actual_text}"
        ) from error


def assert_login_page(login_page):
    current_url = login_page.current_url()
    assert "/login" in current_url.lower(), (
        "Không ở trang đăng nhập.\n"
        f"URL thực tế: {current_url}"
    )


# ============================================================
# KIỂM THỬ TC_1 ĐẾN TC_8
# ============================================================

def test_TC_1_LG04_login_success_redirect_dashboard(login_page):
    """TC_23 (LG04): Đăng nhập thành công và chuyển hướng /dashboard."""
    print("\n[RUNNING] TC_1 (LG04): login success redirect /dashboard")
    # Arrange
    username = ACCOUNT["username"]
    password = ACCOUNT["password"]

    # Act
    login_page.login(username, password)

    # Assert
    assert login_page.is_dashboard(), (
        f"Không chuyển hướng tới {DASHBOARD_URL}. "
        f"URL thực tế: {login_page.current_url()}"
    )
    assert len(login_page.driver.get_cookies()) > 0, (
        "Không có session cookie nào được tạo sau khi đăng nhập."
    )


def test_TC_2_LG05_wrong_password_no_session(login_page):
    """TC_2 (LG05): Sai mật khẩu không tạo phiên và báo lỗi chung."""
    print("\n[RUNNING] TC_2 (LG05): wrong password no session")
    # Arrange
    driver = login_page.driver
    username = ACCOUNT["username"]
    wrong_password = ACCOUNT["password"] + "_wrong"
    expected_error = "Thông tin đăng nhập không hợp lệ."

    # Act
    login_page.login(username, wrong_password)
    assert_message_visible(driver, expected_error)
    driver.get(DASHBOARD_URL)

    # Assert
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: "/login" in d.current_url.lower()
    )
    assert_login_page(login_page)


def test_TC_3_LG05_unknown_username_same_error_message(login_page):
    """TC_3 (LG05): Username/email không tồn tại trả về cùng thông báo lỗi."""
    print("\n[RUNNING] TC_3 (LG05): unknown username same error message")
    # Arrange
    driver = login_page.driver
    expected_error = "Thông tin đăng nhập không hợp lệ."
    valid_user = ACCOUNT["username"]
    wrong_pass = ACCOUNT["password"] + "_wrong"
    unknown_user = "khong_ton_tai@stl.test"

    # Act
    login_page.login(valid_user, wrong_pass)
    assert_message_visible(driver, expected_error)
    err_wrong_pass = login_page.get_error_text().strip()

    login_page.open_login()
    login_page.login(unknown_user, "AnyPassword@123")
    assert_message_visible(driver, expected_error)
    err_unknown_user = login_page.get_error_text().strip()

    # Assert
    assert_login_page(login_page)
    assert err_wrong_pass == err_unknown_user == expected_error, (
        f"Thông báo lỗi không giống nhau.\n"
        f"- Sai mật khẩu: {err_wrong_pass}\n"
        f"- Tài khoản không tồn tại: {err_unknown_user}"
    )


def test_TC_4_LG06_remember_me_persists_session(login_page):
    """TC_4 (LG06): Ghi nhớ đăng nhập duy trì phiên sau khi mở lại trình duyệt."""
    print("\n[RUNNING] TC_4 (LG06): remember me persists session")
    # Arrange
    driver = login_page.driver
    login_with_remember(login_page, ACCOUNT["username"], ACCOUNT["password"])
    assert login_page.is_dashboard()

    remember_cookie = find_remember_cookie(driver)
    assert remember_cookie is not None, (
        "Không tìm thấy cookie remember sau khi đăng nhập có chọn Ghi nhớ."
    )
    saved_cookie = {
        k: v for k, v in remember_cookie.items()
        if k in ("name", "value", "path", "domain", "secure", "expiry", "httpOnly", "sameSite")
    }

    # Act
    new_driver = webdriver.Chrome()
    try:
        new_driver.get(LOGIN_URL)
        new_driver.add_cookie(saved_cookie)
        new_driver.get(DASHBOARD_URL)
        WebDriverWait(new_driver, TIMEOUT).until(
            lambda d: DASHBOARD_URL.rstrip("/") == d.current_url.rstrip("/")
        )
        actual_url = new_driver.current_url.lower()

        # Assert
        assert "/dashboard" in actual_url, (
            f"Không duy trì được phiên đăng nhập. URL thực tế: {new_driver.current_url}"
        )
    finally:
        new_driver.quit()


def test_TC_5_LG06_logout_invalidates_remember_session(login_page):
    """TC_5 (LG06): Đăng xuất xóa/vô hiệu hóa phiên ghi nhớ."""
    print("\n[RUNNING] TC_5 (LG06): logout invalidates remember session")
    # Arrange
    driver = login_page.driver
    login_with_remember(login_page, ACCOUNT["username"], ACCOUNT["password"])
    assert login_page.is_dashboard()

    # Act
    click_logout(driver)
    cookie_after_logout = find_remember_cookie(driver)
    driver.get(DASHBOARD_URL)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: "/login" in d.current_url.lower()
    )

    # Assert
    assert_login_page(login_page)
    assert cookie_after_logout is None, (
        "Cookie remember vẫn còn tồn tại sau khi đăng xuất."
    )


def test_TC_6_LG06_expired_remember_cookie_redirects_login(login_page):
    """TC_6 (LG06): Cookie ghi nhớ hết hiệu lực không tự đăng nhập lại."""
    print("\n[RUNNING] TC_6 (LG06): expired remember cookie redirects login")
    # Arrange
    driver = login_page.driver
    login_with_remember(login_page, ACCOUNT["username"], ACCOUNT["password"])
    assert login_page.is_dashboard()

    remember_cookie = find_remember_cookie(driver)
    assert remember_cookie is not None, "Không tìm thấy cookie remember."

    driver.delete_all_cookies()
    expired_cookie = {
        "name": remember_cookie["name"],
        "value": remember_cookie["value"],
        "path": remember_cookie.get("path", "/"),
        "expiry": 1,
    }

    # Act
    driver.get(LOGIN_URL)
    driver.add_cookie(expired_cookie)
    driver.get(DASHBOARD_URL)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: "/login" in d.current_url.lower()
    )

    # Assert
    assert_login_page(login_page)


def test_TC_7_LG07_password_masked_and_not_in_url(login_page):
    """TC_7 (LG07): Mật khẩu ẩn trên form và không xuất hiện trên URL."""
    print("\n[RUNNING] TC_7 (LG07): password masked and not in url")
    # Arrange
    secret_password = "Secret@123!"
    password_type = login_page.get_password_type()

    # Act
    login_page.login(ACCOUNT["username"], secret_password)
    current_url = login_page.current_url()

    # Assert
    assert password_type == "password", (
        "Ô mật khẩu không có thuộc tính type='password'."
    )
    assert secret_password not in current_url, (
        f"Mật khẩu bị lộ trên URL: {current_url}"
    )


def test_TC_8_LG07_password_not_leaked_in_error_or_page_source(login_page):
    """TC_8 (LG07): Mật khẩu không rò rỉ trong thông báo lỗi hoặc mã nguồn trang."""
    print("\n[RUNNING] TC_8 (LG07): password not leaked in error or page source")
    # Arrange
    driver = login_page.driver
    leak_check_password = "LeakCheckPass#99"
    expected_error = "Thông tin đăng nhập không hợp lệ."

    # Act
    login_page.login(ACCOUNT["username"], leak_check_password)
    assert_message_visible(driver, expected_error)
    error_text = login_page.get_error_text().strip()
    page_source = driver.page_source

    # Assert
    assert error_text == expected_error, (
        f"Nội dung lỗi không đúng: {error_text}"
    )
    assert leak_check_password not in error_text, (
        "Mật khẩu bị rò rỉ trong thông báo lỗi."
    )
    assert leak_check_password not in page_source, (
        "Mật khẩu bị rò rỉ trong mã nguồn trang (page_source)."
    )