"""Configuration for Purolator scraper (Excel I/O)."""
# Input/Output (Excel)
INPUT_FILE  = "Purolator/example_Purolator_input.xlsx"     # change as needed
OUTPUT_FILE = "Purolator/example_Purolator_output.xlsx"    # change as needed

# Column indices in INPUT_FILE (0-based)
PRODUCT_COL = 0      # Product
PARTNUM_COL = 1      # PartNumber
CROSS1_COL  = 2      # InterchangePN (search key)
SOURCE_COL  = 3      # Source

# ChromeDriver
CHROMEDRIVER_PATH = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"

# Behavior
MAX_ALTS          = 20     # -> Cross_2..Cross_21 and Brand_2..Brand_21
TYPE_DELAY        = (0.03, 0.08)
IDLE_DELAY        = (0.35, 0.90)
POST_SUBMIT_PAUSE = 2.0
RESULT_TIMEOUT    = 2.5
PAGE_TIMEOUT      = 30
FAST_MODE         = False
