"""Utility helpers for WIX scraper."""
import time, random, logging
from .config import IDLE_DELAY

logger = logging.getLogger(__name__)

def wait_random():
    t = random.uniform(*IDLE_DELAY)
    logger.debug("Sleeping for %.2f seconds", t)
    time.sleep(t)
