from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from config import locators, settings
from pages.base_page import BasePage


class CertificatePage(BasePage):
    def open(self):
        self.driver.get(settings.CERTIFICATE_URL)

    def _safe_click(self, element):
        """Cuộn phần tử vào giữa màn hình rồi click bằng JS để tránh bị che khuất."""
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        self.driver.execute_script("arguments[0].click();", element)

    def fill_request_form(
        self,
        cert_type="",
        purpose="",
        quantity="",
        email="",
        delivery="",
        other_purpose=None,
        confirm=False,
    ):
        if cert_type != "":
            type_el = self.wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, locators.CERTIFICATE["type"]))
            )
            Select(type_el).select_by_value(cert_type)

        if purpose != "":
            purpose_el = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["purpose"])
            Select(purpose_el).select_by_value(purpose)

        if purpose == "other" and other_purpose is not None:
            other_el = self.wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, locators.CERTIFICATE["other_purpose"]))
            )
            other_el.clear()
            other_el.send_keys(other_purpose)

        if quantity != "":
            qty_el = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["quantity"])
            qty_el.clear()
            qty_el.send_keys(str(quantity))

        if email != "":
            email_el = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["email"])
            email_el.clear()
            email_el.send_keys(email)

        if delivery == "office":
            office_el = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["delivery_office"])
            self._safe_click(office_el)
        elif delivery == "email":
            email_radio = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["delivery_email"])
            self._safe_click(email_radio)

        checkbox = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["confirmation"])
        if confirm and not checkbox.is_selected():
            self._safe_click(checkbox)
        elif not confirm and checkbox.is_selected():
            self._safe_click(checkbox)

    def submit_request(self):
        submit_btn = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["submit"])
        self._safe_click(submit_btn)

    def reset_form(self):
        reset_btn = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["reset"])
        self._safe_click(reset_btn)

    def get_page_text(self):
        return self.driver.find_element(By.TAG_NAME, "main").text

    def get_history_rows(self):
        return self.driver.find_elements(By.CSS_SELECTOR, locators.CERTIFICATE["history_rows"])

    def get_history_ids(self):
        return [int(r.get_attribute("data-request-id")) for r in self.get_history_rows()]

    def get_first_pending_request_id(self):
        for row in self.get_history_rows():
            if row.get_attribute("data-status") == "pending":
                return int(row.get_attribute("data-request-id"))
        return None

    def get_status_by_id(self, request_id):
        selector = f"[data-testid='request-row'][data-request-id='{request_id}']"
        row = self.driver.find_element(By.CSS_SELECTOR, selector)
        return row.get_attribute("data-status")

    def open_cancel_dialog(self, request_id):
        selector = f"[data-testid='request-row'][data-request-id='{request_id}'] button"
        cancel_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
        self._safe_click(cancel_btn)
        self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, locators.CERTIFICATE["cancel_modal"]))
        )

    def dismiss_cancel(self):
        dismiss_btn = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["dismiss_cancel"])
        self._safe_click(dismiss_btn)

    def confirm_cancel(self):
        confirm_btn = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["cancel"])
        self._safe_click(confirm_btn)

    def logout(self):
        logout_btn = self.driver.find_element(By.CSS_SELECTOR, locators.CERTIFICATE["logout_btn"])
        self._safe_click(logout_btn)
        self.wait.until(EC.url_contains("/login"))
