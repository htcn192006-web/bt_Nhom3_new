import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from config.settings import HEADLESS, TIMEOUT


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    if HEADLESS:
        options.add_argument("--headless=new")

    browser = webdriver.Chrome(options=options)
    try:
        browser.implicitly_wait(0)
        browser.set_page_load_timeout(TIMEOUT)
        yield browser
    finally:
        browser.quit()