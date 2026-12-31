from selenium.webdriver.support.ui import WebDriverWait


class BasePage:

    def __init__(self, driver, timeout=10):

        self.driver = driver

        self.wait = WebDriverWait(
            driver,
            timeout
        )

    def open(self, url):

        self.driver.get(url)

    def current_url(self):

        return self.driver.current_url

    def page_title(self):

        return self.driver.title

    def page_source(self):

        return self.driver.page_source