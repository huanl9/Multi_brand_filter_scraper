
"""FRAM site scraping logic (faithful to your original fram.py behavior)."""
import os
import logging
from typing import List
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .config import SEARCH_URL, PAGE_TIMEOUT, PAUSE_BETWEEN
from .utils import is_ddos_page, human_pause

logger = logging.getLogger(__name__)

def scrape_one(driver, part: str) -> List[str]:
    """Return list of related parts or one of ['DDOS'], ['Unknown'], ['OnlyOption']."""
    related_parts: List[str] = []

    # 1) open search page
    driver.get(SEARCH_URL)

    # DDOS check BEFORE interacting
    if is_ddos_page(driver.page_source):
        return ["DDOS"]

    # 2) find search-box, enter part, submit
    wait = WebDriverWait(driver, PAGE_TIMEOUT)
    try:
        input_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input.search_query_adv")))
    except TimeoutException:
        # Some deployments use a different name; your updater used input[name='keyword']
        try:
            input_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='keyword']")))
        except TimeoutException:
            # Keep behavior tight to your original intent: if we can't find the box, treat as Unknown
            return ["Unknown"]

    try:
        input_box.clear()
    except Exception:
        pass
    input_box.send_keys(part)
    input_box.send_keys(Keys.ENTER)

    # original fixed delay
    human_pause(*PAUSE_BETWEEN)

    # DDOS check AFTER submit
    if is_ddos_page(driver.page_source):
        return ["DDOS"]

    # pull product images
    imgs = driver.find_elements(By.CSS_SELECTOR, "img")
    image_urls = [
        img.get_attribute("src")
        for img in imgs
        if img.get_attribute("src") and "media/catalog/product" in img.get_attribute("src")
    ]

    # extract candidate part numbers from filenames
    for url in image_urls:
        filename = os.path.basename(url)
        base = filename.split("_")[0].strip().upper()
        if base and base != part.upper():
            if base not in related_parts:
                related_parts.append(base)

    if not image_urls:
        return ["Unknown"]
    if not related_parts:
        return ["OnlyOption"]
    return related_parts
