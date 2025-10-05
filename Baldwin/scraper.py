"""Site-specific scraping logic for Baldwin."""
from __future__ import annotations
import logging
from typing import List, Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .config import TIMEOUT, SCROLL_PAUSE
from .utils import wait_random

logger = logging.getLogger(__name__)

RowTuple = Tuple[str, str, str, str, bool]  # (part_number, "", brand, description, is_discontinued)

def extract_results(driver, part: str) -> List[RowTuple]:
    """Return list of rows for a given part from Baldwin search page."""
    url = f"https://www.baldwinfilters.com/us/en/search-landing-page.html?searchBox={part}&selectCategory=products"
    logger.info("Navigating to: %s", url)
    driver.get(url)
    wait_random()

    # Quick block/deny check
    if "access denied" in driver.page_source.lower():
        raise RuntimeError("Access Denied")

    try:
        # Scroll to bottom to load lazy content
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            wait_random()
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        WebDriverWait(driver, TIMEOUT).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.result-section"))
        )

        rows = driver.find_elements(By.CSS_SELECTOR, "div.result-section > div.result")
        logger.info("Found %d result(s)", len(rows))
        if not rows:
            return []

        results: List[RowTuple] = []
        for idx, row in enumerate(rows, 1):
            try:
                part_number = row.find_element(By.CSS_SELECTOR, "div.col-title h6 span").text.strip()
                brand_name  = row.find_element(By.CSS_SELECTOR, "div.col-title h3").text.strip()
                desc        = row.find_element(By.CSS_SELECTOR, "div.col-desc .desc").text.strip()
                is_discontinued = "discontinued" in desc.lower()
                results.append((part_number, "", brand_name, desc, is_discontinued))
                logger.debug("Row %d parsed: %s | %s | %s", idx, part_number, brand_name, "Discontinued" if is_discontinued else "Active")
            except Exception as exc:
                logger.warning("Failed to parse row %d: %s", idx, exc)
                continue

        return results

    except TimeoutException:
        logger.warning("Timeout waiting for results for part: %s", part)
        return []
