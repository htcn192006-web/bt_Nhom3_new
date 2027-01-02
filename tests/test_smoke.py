from selenium.webdriver.common.by import By
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from config.settings import BASE_URL


def test_login_page_opens(driver):
    driver.get(BASE_URL + "/login")

    assert "/login" in driver.current_url

    assert driver.find_element(
        By.NAME, "login"
    ).is_displayed()

    assert driver.find_element(
        By.NAME, "password"
    ).is_displayed()