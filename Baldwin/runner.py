"""Entrypoint: reads input Excel, scrapes, writes output Excel."""
from __future__ import annotations
import logging
import os
import sys
from typing import List, Tuple
import pandas as pd
from selenium.common.exceptions import WebDriverException
from .config import INPUT_FILE, OUTPUT_FILE
from .driver_setup import make_driver
from .scraper import extract_results
from .utils import save_progress

logger = logging.getLogger(__name__)

def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

def main() -> int:
    _configure_logging()

    # Pre-flight checks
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
        logger.warning("Input file has 0 rows: %s", INPUT_FILE)
        driver.quit()
        return 0

    # By your convention, the 3rd column contains the part to search.
    part_col = df.columns[2]
    brand_series = pd.Series([""] * total)
    alt_series: List[List[Tuple[str, str]]] = [[] for _ in range(total)]
    failed_parts: List[str] = []

    logger.info("Starting scrape: %d rows", total)

    try:
        for idx, row in enumerate(df.itertuples(index=False), 1):
            part_number = getattr(row, part_col)
            logger.info("[%d/%d] Searching part: %s", idx, total, part_number)

            try:
                results = extract_results(driver, part_number)
            except RuntimeError as exc:
                # Access blocked or similar
                logger.error("Blocked while fetching %s: %s", part_number, exc)
                save_progress(df, brand_series, alt_series, OUTPUT_FILE)
                driver.quit()
                return 10
            except Exception as exc:
                logger.error("Unexpected error for %s: %s", part_number, exc)
                save_progress(df, brand_series, alt_series, OUTPUT_FILE)
                driver.quit()
                return 11

            # Exact match on part number
            matches = [r for r in results if r[0].strip().lower() == str(part_number).lower()]

            if matches:
                brand_text = matches[0][2]
                if matches[0][4]:  # discontinued
                    brand_text += " Discontinued"
                brand_series.iloc[idx - 1] = brand_text.strip()

                # Cross references = all rows except the exact match
                alts = [
                    (r[0], r[2] + (" Discontinued" if r[4] else ""))
                    for r in results if r[0].strip().lower() != str(part_number).lower()
                ]
                alt_series[idx - 1] = alts

            elif results:
                # No exact match but results exist → treat as cross-references
                brand_series.iloc[idx - 1] = "Unknown"
                alt_series[idx - 1] = [
                    (r[0], r[2] + (" Discontinued" if r[4] else "")) for r in results
                ]
                logger.info("No exact match for %s; cross-references recorded.", part_number)
            else:
                # No results at all
                brand_series.iloc[idx - 1] = "Unknown"
                alt_series[idx - 1] = []
                failed_parts.append(str(part_number))

            # Save every 10 rows or at the end
            if idx % 10 == 0 or idx == total:
                save_progress(df, brand_series, alt_series, OUTPUT_FILE)

    except Exception as exc:
        logger.exception("Fatal error; saving progress before exit.")
        save_progress(df, brand_series, alt_series, OUTPUT_FILE)
        driver.quit()
        return 12

    driver.quit()
    logger.info("Completed. Output saved to: %s", OUTPUT_FILE)

    if failed_parts:
        logger.warning("%d part(s) returned no results: %s", len(failed_parts), ", ".join(failed_parts[:20]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
