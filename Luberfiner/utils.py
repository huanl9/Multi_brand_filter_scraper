"""Utility helpers: waits and Excel output shaping."""
from __future__ import annotations
import logging, random, time
from typing import List, Tuple, Iterable
import pandas as pd
from .config import IDLE_DELAY, MAX_ALTS

logger = logging.getLogger(__name__)

def wait_random(min_max: tuple | None = None) -> None:
    """Sleep a random duration to mimic human browsing."""
    a, b = (min_max or IDLE_DELAY)
    t = random.uniform(a, b)
    logger.debug("Sleeping for %.2f seconds", t)
    time.sleep(t)

def _widen_alts(alt_list: List[Tuple[str, str]]) -> List[str]:
    """Flatten (part, type) pairs into Cross_i/Brand_i columns up to MAX_ALTS."""
    flat: List[str] = []
    for i in range(MAX_ALTS):
        if i < len(alt_list):
            flat += [alt_list[i][0], alt_list[i][1]]
        else:
            flat += ["", ""]
    return flat

def save_progress(df: pd.DataFrame, brand_series: pd.Series, alt_series: Iterable[List[Tuple[str, str]]], filename: str) -> None:
    out = df.copy()
    out.insert(3, "Brand_1", brand_series)
    alt_cols = pd.DataFrame(
        [_widen_alts(a) for a in alt_series],
        columns=[f"Cross_{i+1}" if j % 2 == 0 else f"Brand_{i+1}" for i in range(MAX_ALTS) for j in range(2)]
    )
    out = pd.concat([out, alt_cols], axis=1)
    out.to_excel(filename, index=False)
    logger.info("Progress saved to %s", filename)
