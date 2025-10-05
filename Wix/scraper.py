"""Core scraping logic for WIX filters."""
from __future__ import annotations
import logging, time, re
from typing import List, Tuple, Set
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .config import RESULT_TIMEOUT, POST_SUBMIT_PAUSE
from .utils import wait_random

logger = logging.getLogger(__name__)

WIX_RE       = re.compile(r"\bwix\b", re.I)
PROT_RE      = re.compile(r"pro[\-\s]?tec", re.I)
BAD_RE       = re.compile(r"(micro\-gard\-wix|wix\s*europe|wix\s*venezuela|wix\s*china)", re.I)
SUPERCED_RE  = re.compile(r"superceded|superseded", re.I)

def _is_wix_or_protec(name: str) -> bool:
    return (WIX_RE.search(name) or PROT_RE.search(name)) and not BAD_RE.search(name)

def _first_token(text: str) -> str:
    return re.split(r"[^\w\-]", (text or "").strip(), 1)[0]

def _status_suffix(cell_text: str) -> str:
    t = (cell_text or "").lower()
    if "discontinu" in t: return " discontinued"
    if "superceded" in t or "superseded" in t: return " superceded"
    return ""

def _enter_widget_context(driver) -> None:
    driver.switch_to.default_content()
    # Try up to 3 nested iframes (as in your original)
    for _ in range(3):
        if driver.find_elements(By.ID, "Part1") or driver.find_elements(By.ID, "PartNumber"):
            return
        frames = driver.find_elements(By.TAG_NAME, "iframe")
        if not frames:
            break
        driver.switch_to.frame(frames[0])
    raise RuntimeError("Widget frame not found")

def _grab_rows(driver) -> List[Tuple[str, str, str]]:
    # Table IDs you used before
    tables = (
        driver.find_elements(By.ID, "gvResults") or
        driver.find_elements(By.ID, "gvPL") or
        driver.find_elements(By.CSS_SELECTOR, "table.mGrid")
    )
    if not tables:
        return []
    rows: List[Tuple[str, str, str]] = []
    for tr in tables[0].find_elements(By.XPATH, ".//tr")[1:]:
        tds = tr.find_elements(By.TAG_NAME, "td")
        if len(tds) >= 4:
            comp = tds[1].text.strip()
            manuf = tds[2].text.strip()
            wixpn = tds[3].text.strip()
            rows.append((comp, manuf, wixpn))
    return rows

def scrape_part(driver, part_number: str) -> List[str]:
    """Return ["Unknown"], ["OnlyOption"], or a list of related WIX part numbers (strings)."""
    url = "https://www.wixfilters.com/en-us/filter-finder.html"
    logger.info("Navigating to WIX: %s", url)
    driver.get(url)
    wait_random()

    try:
        _enter_widget_context(driver)

        # Your original button + scroll + JS-click fallback
        search_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "Part1"))
        )
        search_box.clear()
        search_box.send_keys(part_number)

        btn = driver.find_element(By.ID, "btnSearch")
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
        time.sleep(0.3)
        try:
            btn.click()
        except Exception:
            driver.execute_script("arguments[0].click();", btn)

        time.sleep(POST_SUBMIT_PAUSE)

        # Wait for any known results table or issues grid
        WebDriverWait(driver, RESULT_TIMEOUT).until(
            lambda d: (d.find_elements(By.ID, "gvResults") or
                       d.find_elements(By.ID, "gvPL") or
                       d.find_elements(By.ID, "gvissues"))
        )

        # If site shows the "issues" grid, treat as competitor-only page like your code did
        if driver.find_elements(By.ID, "gvissues"):
            return ["Unknown"]

        rows = _grab_rows(driver)
        if not rows:
            return ["Unknown"]

        # Exact WIX/Pro-Tec hit for Brand_1 (we return only alternates here; Brand_1 set in runner)
        own = next(((c, m, w) for c, m, w in rows
                    if _first_token(c).upper() == part_number.upper() and _is_wix_or_protec(m)), None)
        # Collect alternates (WIX/Pro-Tec only), dedup by code
        seen: Set[str] = {part_number.upper()}
        related: List[str] = []

        for comp, manuf, wixpn in rows:
            if not _is_wix_or_protec(manuf):
                continue
            wix_code = (wixpn or _first_token(comp)).strip()
            if not wix_code:
                continue
            if wix_code.upper() in seen:
                continue
            seen.add(wix_code.upper())
            related.append(wix_code)

        if not related:
            return ["OnlyOption"]
        return related

    except TimeoutException:
        logger.warning("Timeout waiting for WIX results for %s", part_number)
        return ["Unknown"]
    except Exception as exc:
        logger.warning("Unexpected error for %s: %s", part_number, exc)
        return ["Unknown"]
    finally:
        driver.switch_to.default_content()
