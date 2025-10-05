"""Purolator site scraping logic (frames + tiles), Excel-friendly."""
from __future__ import annotations
import logging, time, random
from typing import List, Tuple, Union
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from .config import TYPE_DELAY, POST_SUBMIT_PAUSE, RESULT_TIMEOUT, FAST_MODE
from .utils import human_sleep

logger = logging.getLogger(__name__)

PART_FINDER_URL = "https://www.purolatornow.com/en/part-finder.html"
PART_CONTAINER_CSS = "div.parts-container div.part-container"
PART_NUM_CSS       = "div.part-number"
PART_BRAND_CSS     = "div.part-brand"
PART_DESC_CSS      = "div.part-description"
SEARCH_BTN_CSS     = "div.search-container button"

def _switch_into_widget(driver) -> None:
    driver.switch_to.default_content()
    for fr in driver.find_elements(By.CSS_SELECTOR, "iframe"):
        driver.switch_to.frame(fr)
        try:
            driver.find_element(By.CSS_SELECTOR, 'li[data-tracking-value="By Part Number"]')
            return
        except NoSuchElementException:
            driver.switch_to.default_content()
    raise RuntimeError("Widget iframe not found")

def _collect_parts_recursive(driver) -> List[Tuple[str, str]]:
    found: List[Tuple[str, str]] = []

    def walk():
        for pc in driver.find_elements(By.CSS_SELECTOR, PART_CONTAINER_CSS):
            try:
                num = pc.find_element(By.CSS_SELECTOR, PART_NUM_CSS).text.strip()
            except NoSuchElementException:
                continue
            brand = ""
            try:
                brand = pc.find_element(By.CSS_SELECTOR, PART_BRAND_CSS).text.strip()
            except NoSuchElementException:
                pass
            try:
                desc = pc.find_element(By.CSS_SELECTOR, PART_DESC_CSS).text.strip()
                if desc:
                    brand = f"{brand} {desc}".strip()
            except NoSuchElementException:
                pass
            brand = brand.replace("™","").strip()
            if num:
                found.append((num, brand))
        for fr in driver.find_elements(By.CSS_SELECTOR, "iframe"):
            try:
                driver.switch_to.frame(fr); walk()
            except Exception:
                pass
            finally:
                try:
                    driver.switch_to.parent_frame()
                except Exception:
                    driver.switch_to.default_content()

    driver.switch_to.default_content(); walk(); return found

def scrape_part(driver, part: str, idx: int, total: int) -> Tuple[str, Union[List[Tuple[str,str]], List[str]]]:
    logger.info("(%d/%d) %s", idx, total, part)
    driver.get(PART_FINDER_URL)

    try:
        _switch_into_widget(driver)
        tab = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'li[data-tracking-value="By Part Number"]'))
        )
        if "active" not in tab.get_attribute("class"):
            tab.click(); human_sleep(0.2, 0.4)

        box = WebDriverWait(driver, 12).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.search-input-container input"))
        )
        box.clear()
        for ch in part:
            box.send_keys(ch); time.sleep(random.uniform(*TYPE_DELAY))
        WebDriverWait(driver, 4).until(lambda d: box.get_attribute("value").strip().upper() == part.upper())
        logger.debug("typed → %r", box.get_attribute("value"))

        box.send_keys(Keys.ENTER)
        time.sleep(0.4)
        if not _collect_parts_recursive(driver):
            try:
                driver.find_element(By.CSS_SELECTOR, SEARCH_BTN_CSS).click()
            except NoSuchElementException:
                pass

        time.sleep(POST_SUBMIT_PAUSE)

        end = time.time() + RESULT_TIMEOUT
        parts: List[Tuple[str,str]] = []
        while time.time() < end:
            parts = _collect_parts_recursive(driver)
            if parts:
                break
            time.sleep(0.4)

        if FAST_MODE:
            logger.debug("parts sample → %s", parts[:2])

        if not parts:
            return ("", ["Unknown"])

        brand1 = next((b for n, b in parts if n.upper() == part.upper()), "")
        alts   = [(n, b) for n, b in parts if n.upper() != part.upper()]

        if not alts:
            return (brand1, ["OnlyOption"])

        logger.info("→ %d alternates", len(alts))
        return (brand1, alts)

    except Exception as boom:
        driver.switch_to.default_content()
        logger.warning("Selenium error: %s", boom)
        return ("", ["Unknown"])
