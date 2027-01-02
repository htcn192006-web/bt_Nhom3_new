from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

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
            raise RuntimeError(
                f"Chưa cấu hình selector: CERTIFICATE[{key}]"
            )

        return (By.CSS_SELECTOR, value)

    def find_visible(self, key):

        return self.wait.until(
            EC.visibility_of_element_located(
                self._locator(key)
            )
        )

    def find_clickable(self, key):

        return self.wait.until(
            EC.element_to_be_clickable(
                self._locator(key)
            )
        )

    def get_history_text(self):

        return self.find_visible("history").text

    def click_reset(self):

        self.find_clickable("reset").click()

    def click_submit(self):

        self.find_clickable("submit").click()