from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from config.settings import CERTIFICATE_URL, TIMEOUT
from config.locators import CERTIFICATE


class CertificatePage(BasePage):
    def __init__(self, driver):
        super().__init__(driver, TIMEOUT)

    def open_certificate(self):
        self.open(CERTIFICATE_URL)

    def _locator(self, key):
        value = CERTIFICATE.get(key)
        if not value:
            raise RuntimeError(f"Chưa cấu hình selector: CERTIFICATE[{key}]")
        return (By.CSS_SELECTOR, value)

    def find_visible(self, key):
        locator = key if isinstance(key, tuple) else self._locator(key)
        return super().find_visible(locator)

    def find_clickable(self, key):
        locator = key if isinstance(key, tuple) else self._locator(key)
        return super().find_clickable(locator)

    def get_history_text(self):
        return self.find_visible("history").text

    def click_submit(self):
        self.find_clickable("submit").click()

    def click_reset(self):
        self.find_clickable("reset").click()