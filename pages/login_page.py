
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage

from config.settings import LOGIN_URL, DASHBOARD_URL, TIMEOUT
from config.locators import LOGIN

ACTION_DELAY = 2


class LoginPage(BasePage):

    def __init__(self, driver):
        super().__init__(driver, TIMEOUT)

    def _locator(self, key):
        """
        Lấy CSS selector từ config/locators.py.
        Không sử dụng selector mặc định hoặc selector minh họa.
        """
        value = LOGIN.get(key)

        if not value:
            raise RuntimeError(
                f"Chưa cấu hình selector: LOGIN[{key}] "
                "trong config/locators.py"
            )

        return (By.CSS_SELECTOR, value)

    def open_login(self):
        """Mở trang đăng nhập."""
        self.open(LOGIN_URL)

        self.wait.until(
            EC.visibility_of_element_located(
                self._locator("username")
            )
        )

        time.sleep(ACTION_DELAY)

    def enter_username(self, username):
        """Nhập tên đăng nhập hoặc email."""
        element = self.wait.until(
            EC.visibility_of_element_located(
                self._locator("username")
            )
        )

        element.clear()
        element.send_keys(username)

        time.sleep(ACTION_DELAY)

    def enter_password(self, password):
        """Nhập mật khẩu."""
        element = self.wait.until(
            EC.visibility_of_element_located(
                self._locator("password")
            )
        )

        element.clear()
        element.send_keys(password)

        time.sleep(ACTION_DELAY)

    def click_login(self):
        """Nhấn nút đăng nhập."""
        element = self.wait.until(
            EC.element_to_be_clickable(
                self._locator("submit")
            )
        )

        element.click()

        time.sleep(ACTION_DELAY)

    def submit_using_enter(self):
        """Gửi form bằng phím Enter."""
        element = self.wait.until(
            EC.visibility_of_element_located(
                self._locator("password")
            )
        )

        element.send_keys(Keys.ENTER)

        time.sleep(ACTION_DELAY)

    def login(self, username, password):
        """Thực hiện đầy đủ thao tác đăng nhập."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def is_dashboard(self):
        """Kiểm tra đã chuyển đến trang Dashboard."""
        return self.wait.until(
            lambda d: DASHBOARD_URL.rstrip("/")
            == d.current_url.rstrip("/")
        )

    def get_password_type(self):
        """Kiểm tra kiểu hiển thị của trường mật khẩu."""
        element = self.wait.until(
            EC.presence_of_element_located(
                self._locator("password")
            )
        )

        return element.get_attribute("type")

    def get_username_element(self):
        """Lấy phần tử username."""
        return self.wait.until(
            EC.visibility_of_element_located(
                self._locator("username")
            )
        )

    def get_password_element(self):
        """Lấy phần tử password."""
        return self.wait.until(
            EC.visibility_of_element_located(
                self._locator("password")
            )
        )

    def get_remember_element(self):
        """Lấy checkbox ghi nhớ phiên đăng nhập."""
        return self.wait.until(
            EC.presence_of_element_located(
                self._locator("remember")
            )
        )

    def get_error_elements(self):
        """Lấy danh sách thông báo lỗi."""
        return self.driver.find_elements(
            *self._locator("errors")
        )

    def get_error_text(self):
        """Lấy nội dung thông báo lỗi đang hiển thị."""
        elements = self.get_error_elements()

        return "\n".join(
            element.text
            for element in elements
            if element.is_displayed() and element.text.strip()
        )

    def is_remember_checked(self):
        """Kiểm tra trạng thái checkbox ghi nhớ."""
        return self.get_remember_element().is_selected()
