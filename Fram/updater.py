
"""FRAM line-name updater: fills BRAND columns by querying FRAM for each CROSS value."""
from __future__ import annotations
import logging, re, time
from typing import List
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from .config import INPUT_CSV_UPDATE, OUTPUT_CSV_UPDATE, SEARCH_URL, PAGE_TIMEOUT, RANDOM_PAUSE
from .driver_setup import make_driver
from .utils import configure_logging, is_ddos_page
import random

logger = logging.getLogger(__name__)

def classify_line(text: str) -> str:
    t = (text or "").upper()
    if "DRIVE" in t:               return "FRAM DRIVE"
    if "FRESH BREEZE" in t:        return "FRAM FRESH BREEZE"
    if "EXTRA GUARD" in t:         return "FRAM EXTRA GUARD"
    if "ULTRA SYNTHETIC" in t:     return "FRAM ULTRA SYNTHETIC"
    if "TOUGH GUARD" in t:         return "FRAM TOUGH GUARD"
    if "ENDURANCE" in t:           return "FRAM ENDURANCE"
    if "TRUEAIR" in t:             return "FRAM TRUEAIR"
    return "FRAM " + (text or "").strip()

SEARCH_INPUT_SELECTORS = [
    "input[name='keyword']",
    "input.search_query_adv",
]

def lookup_line_name(driver, part: str) -> str:
    driver.get(SEARCH_URL)
    try:
        box = None
        last_exc = None
        for css in SEARCH_INPUT_SELECTORS:
            try:
                box = WebDriverWait(driver, PAGE_TIMEOUT).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, css))
                )
                break
            except Exception as exc:
                last_exc = exc
                continue
        if box is None:
            raise last_exc or TimeoutException("Search input not found")

        box.clear()
        box.send_keys(part)
        box.send_keys(Keys.ENTER)

        WebDriverWait(driver, PAGE_TIMEOUT).until(
            EC.any_of(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1")),
                EC.presence_of_element_located(
                    (By.XPATH, "//*[contains(translate(text(),'NO PARTS FIT','no parts fit'),'no parts fit')]")
                )
            )
        )

        if is_ddos_page(driver.page_source):
            return "DDOS"
        if "no parts fit" in driver.page_source.lower():
            return "Unknown"

        h1 = driver.find_element(By.CSS_SELECTOR, "h1").text
        return classify_line(h1)

    except TimeoutException:
        return "DDOS"
    except Exception:
        return "Unknown"

def run_updater(headless: bool = True) -> int:
    configure_logging()
    logger.info("Loading updater input CSV: %s", INPUT_CSV_UPDATE)
    df = pd.read_csv(INPUT_CSV_UPDATE)

    # Identify CROSS columns
    cross_cols: List[str] = [c for c in df.columns if c.upper().startswith("CROSS")]
    if not cross_cols:
        logger.error("No CROSS* columns found in input.")
        return 2

    logger.info("Found %d CROSS columns.", len(cross_cols))
    driver = make_driver(headless=headless)

    try:
        for col in cross_cols:
            # brand column is assumed to be immediately to the right
            idx = df.columns.get_loc(col)
            if idx + 1 >= len(df.columns):
                logger.warning("No adjacent BRAND column for %s; skipping.", col)
                continue
            brand_col = df.columns[idx + 1]
            logger.info("Processing %s -> %s", col, brand_col)

            for row_idx, part in df[col].items():
                part = str(part).strip()
                if not part or part.lower() in {"nan", "unknown", "onlyoption", "only option"}:
                    continue

                current = str(df.at[row_idx, brand_col]).strip().lower()
                if current and current not in {"nan", "unknown", "onlyoption", "only option"}:
                    continue

                name = lookup_line_name(driver, part)
                df.at[row_idx, brand_col] = name
                logger.info("  %s -> %s", part, name)

                # polite pause
                time.sleep(random.uniform(*RANDOM_PAUSE))
    finally:
        driver.quit()

    df.to_csv(OUTPUT_CSV_UPDATE, index=False)
    logger.info("Saved updated file to %s", OUTPUT_CSV_UPDATE)
    return 0
