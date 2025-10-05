
"""WebDriver factory for FRAM scraper (minimal, based on your working code)."""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from .config import CHROMEDRIVER_PATH

def make_driver() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--start-maximized")
    service = Service(executable_path=CHROMEDRIVER_PATH)
    return webdriver.Chrome(service=service, options=options)
