"""Site-specific scraping logic for Luberfiner.

Mirrors original working behavior:
- Navigate to single-part result URL with partno query.
- Scroll once to trigger lazy content.
- Wait for #multiPartSearchResults tbody tr.
- Parse rows with 4 <td>: (part_number, part_type, brand, guide).
- Return list of tuples.
"""
from __future__ import annotations
import logging, time
from typing import List, Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from .config import TIMEOUT, SCROLL_PAUSE
from .utils import wait_random

logger = logging.getLogger(__name__)

Row = Tuple[str, str, str, str]  # (part_number, part_type, brand, guide)

def extract_results(driver, part: str) -> List[Row]:
    url = f"https://luberfiner.com/single-part-search-result/?partno={part}"
    logger.info("Navigating to: %s", url)
    driver.get(url)
    time.sleep(1)
    wait_random()

    # Scroll once to load lazy content
    driver.execute_script("window.scrollBy(0, 500);")
    time.sleep(SCROLL_PAUSE)

    try:
        WebDriverWait(driver, TIMEOUT).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#multiPartSearchResults tbody tr"))
        )
    except TimeoutException:
        logger.warning("Timeout waiting for results table for %s", part)
        return []

    rows = driver.find_elements(By.CSS_SELECTOR, "#multiPartSearchResults tbody tr")
    logger.info("Table row count: %d", len(rows))
    if not rows:
        return []

    results: List[Row] = []
    for idx, row in enumerate(rows, 1):
        cols = row.find_elements(By.TAG_NAME, "td")
        if len(cols) == 4:
            part_number = cols[0].text.strip()
            part_type   = cols[1].text.strip()
            brand       = cols[2].text.strip()
            guide       = cols[3].text.strip()
            results.append((part_number, part_type, brand, guide))
            logger.debug("Row %d: %s | %s | %s", idx, part_number, part_type, brand)
        else:
            logger.debug("Row %d has %d column(s), expected 4", idx, len(cols))

    return results
