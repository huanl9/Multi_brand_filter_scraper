
"""Configuration for Premium Guard scraper (Excel I/O)."""

# I/O
INPUT_FILE  = "PremiumGuard/example_PremiumGuard_input.xlsx"    # change as needed
OUTPUT_FILE = "PremiumGuard/example_PremiumGuard_output.xlsx"   # change as needed

# Site / Driver
URL = "https://www.pgfilters.com/product-catalog/"
CHROMEDRIVER_PATH = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"

# Behavior
MAX_ALTS          = 20
TYPE_DELAY        = (0.03, 0.08)
IDLE_DELAY        = (0.30, 0.80)
POST_SUBMIT_PAUSE = 1.0
PAGE_TIMEOUT      = 30
