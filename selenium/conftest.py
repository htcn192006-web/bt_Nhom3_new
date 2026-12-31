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

    browser.implicitly_wait(0)

    yield browser

    browser.quit()