"""Entrypoint for Purolator scraper (Excel I/O)."""
from __future__ import annotations
import logging, sys, os
from typing import List, Tuple, Union
import pandas as pd
from selenium.common.exceptions import WebDriverException
from .config import INPUT_FILE, OUTPUT_FILE, CROSS1_COL, MAX_ALTS
from .driver_setup import make_driver
from .scraper import scrape_part
from .utils import human_sleep, widen_alts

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
        df_in = pd.read_excel(INPUT_FILE, dtype=str, keep_default_na=False)
    except Exception as exc:
        logger.error("Failed to read Excel: %s", exc)
        driver.quit()
        return 4

    total = len(df_in)
    if total == 0:
        logger.warning("Input has 0 rows: %s", INPUT_FILE)
        driver.quit(); return 0

    brand1_series = pd.Series([""] * total)
    alt_series    = pd.Series([[]] * total)

    logger.info("Starting Purolator scrape with %d rows", total)

    for idx, row in enumerate(df_in.itertuples(index=False), start=1):
        part = getattr(row, df_in.columns[CROSS1_COL])
        brand1, alts = scrape_part(driver, part, idx, total)

        # Duplicate cross-detection vs previous row
        if idx > 1 and isinstance(alts, list) and alts and isinstance(alts[0], tuple):
            prev = alt_series.iloc[idx-2]
            if prev and isinstance(prev, list) and prev and isinstance(prev[0], tuple):
                prev_nums = {c for c, _ in prev}
                if any(c in prev_nums for c, _ in alts):
                    alts = ["Double"]

        brand1_series.iloc[idx-1] = brand1
        alt_series.iloc[idx-1]    = alts
        human_sleep()

        if idx % 25 == 0 or idx == total:
            out = df_in.copy()
            insert_at = CROSS1_COL + 1
            if "Brand_1" not in out.columns:
                out.insert(insert_at, "Brand_1", brand1_series)
            else:
                out["Brand_1"] = brand1_series
            out = pd.concat([out, widen_alts(alt_series, MAX_ALTS)], axis=1)
            out.to_excel(OUTPUT_FILE, index=False)
            logger.info("Checkpoint %d/%d saved to %s", idx, total, OUTPUT_FILE)

    # final save
    out = df_in.copy()
    insert_at = CROSS1_COL + 1
    if "Brand_1" not in out.columns:
        out.insert(insert_at, "Brand_1", brand1_series)
    else:
        out["Brand_1"] = brand1_series
    out = pd.concat([out, widen_alts(alt_series, MAX_ALTS)], axis=1)
    out.to_excel(OUTPUT_FILE, index=False)
    driver.quit()
    logger.info("Completed. Output saved to: %s", OUTPUT_FILE)
    return 0

if __name__ == "__main__":
    sys.exit(main())
