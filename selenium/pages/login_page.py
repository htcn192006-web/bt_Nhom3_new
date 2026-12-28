from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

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
            raise RuntimeError(
                f"Chưa cấu hình selector: LOGIN[{key}]"
            )

        return (By.CSS_SELECTOR, value)

    def enter_username(self, username):

        element = self.wait.until(
            EC.visibility_of_element_located(
                self._locator("username")
            )
        )

        element.clear()

        element.send_keys(username)

    def enter_password(self, password):

        element = self.wait.until(
            EC.visibility_of_element_located(
                self._locator("password")
            )
        )

        element.clear()

        element.send_keys(password)

    def click_login(self):

        element = self.wait.until(
            EC.element_to_be_clickable(
                self._locator("submit")
            )
        )

        element.click()

    def login(self, username, password):

        self.enter_username(username)

        self.enter_password(password)

        self.click_login()

    def is_dashboard(self):

        return self.wait.until(
            lambda d: DASHBOARD_URL.rstrip("/")
            == d.current_url.rstrip("/")
        )

    def get_password_type(self):

        element = self.driver.find_element(
            *self._locator("password")
        )

        return element.get_attribute("type")