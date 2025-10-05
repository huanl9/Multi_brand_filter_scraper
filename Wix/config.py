"""Configuration for WIX scraper."""
INPUT_FILE  = "Wix/example_Wix_input.xlsx"
OUTPUT_FILE = "Wix/example_Wix_output.xlsx"
CHROMEDRIVER_PATH = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"

HEADLESS = False
MAX_ALTS = 20
TYPE_DELAY = (0.03, 0.08)
IDLE_DELAY = (0.30, 0.80)
POST_SUBMIT_PAUSE = 0.6
RESULT_TIMEOUT = 10
PAGE_TIMEOUT = 30
