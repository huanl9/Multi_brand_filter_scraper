
"""Entrypoint for FRAM scraper (Excel I/O, same pattern as Baldwin)."""
from __future__ import annotations
import logging, sys, os
from typing import List
import pandas as pd
from selenium.common.exceptions import WebDriverException
from .config import INPUT_FILE, OUTPUT_FILE, PAUSE_BETWEEN
from .driver_setup import make_driver
from .scraper import scrape_one
from .utils import human_pause

logger = logging.getLogger(__name__)

def _configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

def main() -> int:
    _configure_logging()

    if not os.path.exists(INPUT_FILE):
        logger.error("Input file not found: %s", INPUT_FILE)
        return 2

    try:
        driver = make_driver()
    except WebDriverException as exc:
        logger.error("ChromeDriver error: %s", exc)
        return 3

    try:
        df = pd.read_excel(INPUT_FILE, dtype=str)
    except Exception as exc:
        logger.error("Failed to read Excel: %s", exc)
        driver.quit()
        return 4

    total = len(df)
    if total == 0:
        logger.warning("Input has 0 rows: %s", INPUT_FILE)
        driver.quit()
        return 0

    # Convention: third column is the searched part (InterchangePN)
    part_col = df.columns[2]
    related_lists: List[List[str]] = []

    logger.info("Starting FRAM scrape with %d rows", total)
    for idx, row in enumerate(df.itertuples(index=False), 1):
        part = str(getattr(row, part_col))
        logger.info("[%d/%d] Searching part: %s", idx, total, part)
        try:
            res = scrape_one(driver, part)
        except Exception as exc:
            logger.error("Unexpected error for %s: %s", part, exc)
            res = ["Unknown"]
        related_lists.append(res)
        human_pause(*PAUSE_BETWEEN)

    # Expand Related_i columns
    max_len = max(len(r) for r in related_lists) if related_lists else 0
    out = df.copy()
    for i in range(max_len):
        out[f"Related_{i+1}"] = [r[i] if i < len(r) else "" for r in related_lists]

    try:
        out.to_excel(OUTPUT_FILE, index=False)
        logger.info("Completed. Output saved to %s", OUTPUT_FILE)
    finally:
        driver.quit()

    return 0

if __name__ == "__main__":
    sys.exit(main())
