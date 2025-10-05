
"""Configuration for FRAM scraper (Excel I/O, same style as Baldwin)."""

# Excel 
INPUT_FILE  = "Fram/example_fram_input.xlsx"    
OUTPUT_FILE = "Fram/example_fram_output.xlsx"  

# ChromeDriver
CHROMEDRIVER_PATH = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"

# Site
SEARCH_URL  = "https://www.fram.com/parts-search"

# Timings
PAGE_TIMEOUT = 10
PAUSE_BETWEEN = (1.5, 2.5)  # random sleep between steps
