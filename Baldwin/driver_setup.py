"""Chrome WebDriver factory with basic anti-detection settings."""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from .config import CHROMEDRV

def make_driver() -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument("--disable-blink-features=AutomationControlled")

    service = Service(executable_path=CHROMEDRV)
    driver = webdriver.Chrome(service=service, options=options)

    # Minimal, early anti-detection snippet
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"}
    )
    return driver
