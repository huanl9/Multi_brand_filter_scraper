"""Utility helpers for waiting and saving output."""
from __future__ import annotations
import logging
import random
import time
from typing import Iterable, List, Tuple
import pandas as pd
from .config import IDLE_DELAY, MAX_ALTS

logger = logging.getLogger(__name__)

def wait_random() -> None:
    """Sleep a random time in the configured interval to mimic human behavior."""
    t = random.uniform(*IDLE_DELAY)
    logger.debug("Sleeping for %.2f seconds", t)
    time.sleep(t)

def _widen_alts(alt_list: List[Tuple[str, str]]) -> List[str]:
    """Flatten list of (cross, brand) pairs into [Cross_1, Brand_1, Cross_2, Brand_2, ...] with MAX_ALTS padding."""
    flattened: List[str] = []
    for i in range(MAX_ALTS):
        if i < len(alt_list):
            flattened.extend([alt_list[i][0], alt_list[i][1]])
        else:
            flattened.extend(["", ""])
    return flattened

def save_progress(df: pd.DataFrame, brand_series: pd.Series, alt_series: Iterable[List[Tuple[str, str]]], filename: str) -> None:
    """Write progress to Excel following the expected output schema."""
    out = df.copy()
    out.insert(3, "Brand_1", brand_series)
    alt_cols = pd.DataFrame(
        [_widen_alts(a) for a in alt_series],
        columns=[f"Cross_{i+1}" if j % 2 == 0 else f"Brand_{i+1}" for i in range(MAX_ALTS) for j in range(2)]
    )
    out = pd.concat([out, alt_cols], axis=1)
    out.to_excel(filename, index=False)
    logger.info("Progress saved to %s", filename)
