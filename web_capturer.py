"""Chrome page capture helpers used by AutoLogin and the Tkinter GUI."""

import io

from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class WebCapturer:
    def __init__(self, headless=False):
        self.driver = None
        self.headless = headless
        self._init_driver()

    def _init_driver(self):
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        # Selenium >= 4.6 自带 Selenium Manager，会自动匹配并下载 ChromeDriver。
        self.driver = webdriver.Chrome(options=chrome_options)

    def navigate(self, url):
        self.driver.get(url)

    def wait_for_element(self, by, value, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def take_screenshot(self, element=None):
        if element is not None:
            screenshot = element.screenshot_as_png
        else:
            screenshot = self.driver.get_screenshot_as_png()
        return Image.open(io.BytesIO(screenshot))

    def find_elements_by_xpath(self, xpath):
        return self.driver.find_elements(By.XPATH, xpath)

    def find_element_by_xpath(self, xpath):
        return self.driver.find_element(By.XPATH, xpath)

    def execute_script(self, script, *args):
        return self.driver.execute_script(script, *args)

    def get_page_source(self):
        return self.driver.page_source

    def close(self):
        if self.driver is not None:
            try:
                self.driver.quit()
            finally:
                self.driver = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
