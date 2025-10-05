
"""Utilities: timing, widening, partial save."""
from __future__ import annotations
import logging, random, time
from typing import Iterable, List, Tuple
import pandas as pd
from .config import MAX_ALTS, IDLE_DELAY

logger = logging.getLogger(__name__)

def human_sleep(a: float, b: float) -> None:
    time.sleep(random.uniform(a, b))

def widen(series: pd.Series, n: int) -> pd.DataFrame:
    """Convert a Series of [(cross,brand), ...] into paired Cross_2..Brand_(n+1) columns (PremiumGuard convention)."""
    rows: List[List[str]] = []
    for item in series:
        if isinstance(item, list) and item and isinstance(item[0], tuple):
            pairs = item[:n]
        else:
            pairs = [("", "")]
        flat = [v for p in pairs for v in p]
        # pad to n pairs
        flat += ["",""] * (n - len(pairs))
        rows.append(flat)
    cols = [f"{c}_{i}" for i in range(2, n+2) for c in ("Cross", "Brand")]
    return pd.DataFrame(rows, index=series.index, columns=cols)

def save_partial(df: pd.DataFrame, b1: pd.Series, alt: pd.Series, up_to: int, outfile: str) -> None:
    out = df.copy()
    out.insert(3, "Brand_1", b1)
    out = pd.concat([out, widen(alt, MAX_ALTS)], axis=1)
    out.iloc[:up_to].to_excel(outfile, index=False, engine="openpyxl")
    logger.info("Partial data saved (%d rows) to %s", up_to, outfile)
