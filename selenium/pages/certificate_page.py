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

    # ----- Phần kiểm thử validation form (TV4) -----

    def set_value(self, key, value):
        """Gán giá trị cho ô nhập hoặc danh sách chọn.
        Nếu danh sách chọn không có giá trị này (test giá trị sai) thì thêm vào."""
        element = self.driver.find_element(*self._locator(key))
        self.driver.execute_script(
            """
            const el = arguments[0], value = arguments[1];
            if (el.tagName === 'SELECT' &&
                ![...el.options].some(o => o.value === value)) {
                el.add(new Option(value, value));
            }
            el.value = value;
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
            """,
            element, value,
        )

    def get_value(self, key):
        element = self.driver.find_element(*self._locator(key))
        return element.get_attribute("value")

    def choose_delivery(self, value):
        """value = '' nghĩa là không chọn. Giá trị lạ được gán vào radio đầu tiên."""
        if not value:
            return
        radios = self.driver.find_elements(*self._locator("delivery"))
        assert radios, "Không tìm thấy radio hình thức nhận"
        for radio in radios:
            if radio.get_attribute("value") == value:
                break
        else:
            radio = radios[0]
            self.driver.execute_script("arguments[0].value = arguments[1];", radio, value)
        self.driver.execute_script("arguments[0].click();", radio)

    def get_delivery(self):
        for radio in self.driver.find_elements(*self._locator("delivery")):
            if radio.is_selected():
                return radio.get_attribute("value")
        return ""

    def set_confirmation(self, checked):
        box = self.driver.find_element(*self._locator("confirmation"))
        if box.is_selected() != checked:
            self.driver.execute_script("arguments[0].click();", box)

    def submit_without_browser_check(self):
        """Tắt kiểm tra HTML5 của trình duyệt để kiểm tra phía server (CE02)."""
        button = self.find_clickable("submit")
        self.driver.execute_script(
            "if (arguments[0].form) arguments[0].form.noValidate = true;", button
        )
        self.driver.execute_script("arguments[0].click();", button)
        self.wait.until(EC.staleness_of(button), "Form không được gửi lên server")
        self.find_visible("submit")

    def page_text(self):
        return self.driver.find_element(By.TAG_NAME, "body").text
