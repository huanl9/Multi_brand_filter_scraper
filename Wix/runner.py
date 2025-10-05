"""Entrypoint for WIX scraper."""
import logging, sys, os
import pandas as pd
from selenium.common.exceptions import WebDriverException
from .config import INPUT_FILE, OUTPUT_FILE
from .driver_setup import make_driver
from .scraper import scrape_part

logger = logging.getLogger(__name__)

def _configure_logging():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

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
    part_col = df.columns[2]  # Third column (InterchangePN)
    logger.info("Starting WIX scrape with %d rows", total)

    results = []
    for idx, row in enumerate(df.itertuples(index=False), 1):
        part = getattr(row, part_col)
        logger.info("[%d/%d] Searching WIX part: %s", idx, total, part)
        result = scrape_part(driver, part)
        results.append(result)

    max_len = max(len(r) for r in results)
    for i in range(max_len):
        df[f"Related_{i+1}"] = [r[i] if i < len(r) else "" for r in results]

    df.to_excel(OUTPUT_FILE, index=False)
    logger.info("Completed. Output saved to %s", OUTPUT_FILE)
    driver.quit()
    return 0

if __name__ == "__main__":
    sys.exit(main())
