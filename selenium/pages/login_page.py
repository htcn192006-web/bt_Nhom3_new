from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage
from config.settings import LOGIN_URL, DASHBOARD_URL, TIMEOUT
from config.locators import LOGIN


class LoginPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver, TIMEOUT)

    def open_login(self):
        self.open(LOGIN_URL)

    def _locator(self, key):
        value = LOGIN.get(key)
        if not value:
            raise RuntimeError(f"Chưa cấu hình selector: LOGIN[{key}]")
        return (By.CSS_SELECTOR, value)

    def find_visible(self, key):
        locator = key if isinstance(key, tuple) else self._locator(key)
        return super().find_visible(locator)

    def find_clickable(self, key):
        locator = key if isinstance(key, tuple) else self._locator(key)
        return super().find_clickable(locator)

    def enter_username(self, username):
        element = self.find_visible("username")
        element.clear()
        element.send_keys(username)

    def enter_password(self, password):
        element = self.find_visible("password")
        element.clear()
        element.send_keys(password)

    def click_login(self):
        self.find_clickable("submit").click()

    def submit_with_enter(self):
        self.find_visible("password").send_keys(Keys.ENTER)

    def login(self, username, password):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def enable_remember_me(self):
        checkbox = self.find_visible("remember")
        if not checkbox.is_selected():
            checkbox.click()

    def is_dashboard(self):
        return self.wait.until(
            lambda d: DASHBOARD_URL.rstrip("/")
            == d.current_url.rstrip("/")
        )

    def get_password_type(self):
        return self.find_visible("password").get_attribute("type")

    def get_error_text(self):
        return self.find_visible("errors").text