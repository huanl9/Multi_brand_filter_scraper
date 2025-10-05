
"""Utility helpers (DDOS detection, waits)."""
import time, random

DDOS_PATTERNS = (
    "ddos",
    "ddos-guard",
    "blocked request",
)

def is_ddos_page(html: str) -> bool:
    low = (html or "").lower()
    return any(p in low for p in DDOS_PATTERNS)

def human_pause(a: float, b: float) -> None:
    time.sleep(random.uniform(a, b))
