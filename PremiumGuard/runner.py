
"""Entrypoint for Premium Guard scraper (Excel I/O)."""
from __future__ import annotations
import logging, sys, os
import pandas as pd
from selenium.common.exceptions import WebDriverException, TimeoutException
from .config import INPUT_FILE, OUTPUT_FILE, IDLE_DELAY, MAX_ALTS
from .driver_setup import make_driver
from .scraper import scrape
from .utils import human_sleep, save_partial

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
    except WebDriverException as e:
        logger.error("Failed to start ChromeDriver: %s", e)
        return 1

    try:
        df = pd.read_excel(INPUT_FILE, dtype=str, keep_default_na=False)
    except Exception as e:
        logger.error("Failed to read input file: %s", e)
        driver.quit()
        return 1

    tot = len(df)
    b1 = pd.Series([""] * tot)
    alt = pd.Series([[]] * tot)

    try:
        for i, row in enumerate(df.itertuples(index=False), 1):
            pn = getattr(row, df.columns[2])  # third column
            brand, alts = scrape(driver, pn)
            b1.iloc[i-1], alt.iloc[i-1] = brand, alts
            logger.info("%d/%d: %s → Brand_1=%s, %d alt(s)", i, tot, pn, brand, len(alts))

            if i % 25 == 0 or i == tot:
                save_partial(df, b1, alt, i, OUTPUT_FILE)

            human_sleep(IDLE_DELAY[0], IDLE_DELAY[1])

    except (WebDriverException, TimeoutException, Exception) as fatal:
        logger.error("Fatal error: %s: %s", type(fatal).__name__, fatal)
        save_partial(df, b1, alt, max(i-1, 0), OUTPUT_FILE)
        driver.quit()
        return 1

    driver.quit()
    logger.info("Premium Guard scraping complete. Output saved to %s", OUTPUT_FILE)
    return 0

if __name__ == "__main__":
    sys.exit(main())
