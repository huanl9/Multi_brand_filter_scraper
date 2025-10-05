
"""Premium Guard site scraping logic (keeps your original behavior)."""
from __future__ import annotations
import logging, time, random
from typing import List, Tuple, Set
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import selenium.common.exceptions as EX
from .config import URL, TYPE_DELAY, POST_SUBMIT_PAUSE
from .utils import human_sleep

logger = logging.getLogger(__name__)

def scrape(driver, pn: str) -> Tuple[str, List[Tuple[str, str]]]:
    """Return (brand1, [(cross, brand), ...]) for a single part number on Premium Guard."""
    try:
        driver.get(URL)

        box = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "premiumSearch"))
        )
        box.clear()
        for ch in pn:
            box.send_keys(ch)
            time.sleep(random.uniform(*TYPE_DELAY))
        box.send_keys(Keys.RETURN)

        time.sleep(POST_SUBMIT_PAUSE)

        # "No information" warning
        try:
            WebDriverWait(driver, 3).until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(translate(text(),'NO','no'),'no information available')]"))
            )
            return ("Unknown", [])
        except EX.TimeoutException:
            pass

        # Wait for visible results
        try:
            WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.premiumSearchResults label"))
            )
        except EX.TimeoutException:
            logger.warning("No visible results for %s", pn)
            return ("", [])

        labels = driver.find_elements(By.CSS_SELECTOR, "div.premiumSearchResults label")
        if not labels:
            return ("", [])

        brand1 = ""
        alts: List[Tuple[str, str]] = []
        seen: Set[str] = {pn.upper()}

        for lb in labels:
            code = lb.text.strip()
            if not code:
                continue
            if code.upper() == pn.upper():
                brand1 = "Premium Guard"
            if code.upper() not in seen:
                seen.add(code.upper())
                alts.append((code, "Premium Guard"))

        return (brand1, alts)

    except Exception as e:
        logger.error("Error for %s: %s: %s", pn, type(e).__name__, e)
        return ("", [])
