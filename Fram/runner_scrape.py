
"""Entrypoint for FRAM scraper (related parts from images)."""
import sys
from .scraper import run_scraper

if __name__ == "__main__":
    sys.exit(run_scraper(headless=False))
