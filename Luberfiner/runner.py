"""Entrypoint for Luberfiner scraper (Excel I/O), preserving original logic and outputs."""
from __future__ import annotations
import logging, sys, os
from typing import List, Tuple
import pandas as pd
from selenium.common.exceptions import WebDriverException

from .config import INPUT_FILE, OUTPUT_FILE
from .driver_setup import make_driver
from .scraper import extract_results
from .utils import save_progress, wait_random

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
        logger.error("Failed to read input Excel: %s", exc)
        driver.quit()
        return 4

    total = len(df)
    if total == 0:
        logger.warning("Input has 0 rows: %s", INPUT_FILE)
        driver.quit()
        return 0

    part_col = df.columns[2]  # third column holds the part to query
    brand_series = pd.Series([""] * total)
    alt_series: List[List[Tuple[str, str]]] = [[] for _ in range(total)]
    failed_parts: List[str] = []

    logger.info("Starting Luberfiner scrape: %d rows", total)

    try:
        for i, row in enumerate(df.itertuples(index=False), 1):
            part_number = getattr(row, part_col)
            logger.info("[%d/%d] Searching part number: %s", i, total, part_number)

            try:
                results = extract_results(driver, part_number)
            except Exception as exc:
                logger.error("Connection/Block error for %s: %s", part_number, exc)
                save_progress(df, brand_series, alt_series, OUTPUT_FILE)
                driver.quit()
                return 10

            # Filter Luberfiner brand (case/space-insensitive like original)
            matches = [r for r in results if r[2].replace(" ", "").lower() == "luberfiner"]

            # Exact match by part number within Luberfiner rows
            exact = next((r for r in matches if r[0].strip().lower() == str(part_number).lower()), None)

            if exact:
                brand_series.iloc[i - 1] = f"{exact[2]} {exact[1]}".strip()
                alts = [(r[0], r[1]) for r in matches if r != exact]
                alt_series[i - 1] = alts
            elif matches:
                brand_series.iloc[i - 1] = "Unknown"
                alt_series[i - 1] = [(r[0], r[1]) for r in matches]
                logger.info("No exact match for %s; cross-references recorded.", part_number)
            else:
                brand_series.iloc[i - 1] = "Unknown"
                alt_series[i - 1] = []
                failed_parts.append(str(part_number))

            # Occasional randomized pause
            wait_random()

            # Save every 10 rows or at end
            if i % 10 == 0 or i == total:
                save_progress(df, brand_series, alt_series, OUTPUT_FILE)

    except Exception as exc:
        logger.exception("Fatal error. Saving progress before exit.")
        save_progress(df, brand_series, alt_series, OUTPUT_FILE)
        driver.quit()
        return 12

    driver.quit()
    logger.info("Done. Full output saved to: %s", OUTPUT_FILE)

    if failed_parts:
        logger.warning("%d part(s) returned no results: %s", len(failed_parts), ", ".join(failed_parts[:20]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
