"""Utilities: waits, widening alt columns, partial save."""
from __future__ import annotations
import time, random, logging
from typing import List
import pandas as pd
from .config import IDLE_DELAY, MAX_ALTS

logger = logging.getLogger(__name__)

def human_sleep(lo: float = None, hi: float = None) -> None:
    lo = IDLE_DELAY[0] if lo is None else lo
    hi = IDLE_DELAY[1] if hi is None else hi
    t = random.uniform(lo, hi)
    logger.debug("Sleeping for %.2f seconds", t)
    time.sleep(t)

def widen_alts(series: pd.Series, n: int) -> pd.DataFrame:
    """Expand list of (cross, brand) tuples or flags into Cross_2..Brand_21."""
    rows: List[List[str]] = []
    for item in series:
        if not item:
            item = ["Unknown"]
        if isinstance(item, list) and item and isinstance(item[0], tuple):
            pairs = item[:n]
        else:
            flag  = item[0] if isinstance(item, list) else str(item)
            pairs = [(flag, "")]
        flat: List[str] = []
        for i in range(n):
            if i < len(pairs):
                flat.extend([pairs[i][0], pairs[i][1]])
            else:
                flat.extend(["",""])
        rows.append(flat)
    cols = []
    for i in range(2, n+2):
        cols.extend([f"Cross_{i}", f"Brand_{i}"])
    return pd.DataFrame(rows, columns=cols, index=series.index)
