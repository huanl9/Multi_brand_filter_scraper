
"""Entrypoint for FRAM updater (fill brand line names for CROSS columns)."""
import sys
from .updater import run_updater

if __name__ == "__main__":
    sys.exit(run_updater(headless=True))
