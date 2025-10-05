"""Central configuration for the Luberfiner scraper."""
# I/O (Excel)
INPUT_FILE  = "Luberfiner/example_Luberfiner_input.xlsx"     # change to your real input path/name
OUTPUT_FILE = "Luberfiner/example_Luberfiner_output.xlsx"    # change to your desired output path/name

# ChromeDriver
CHROMEDRIVER_PATH = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"  # update to your path

# Scraper behavior
MAX_ALTS     = 20
IDLE_DELAY   = (0.5, 1.0)   # seconds (min,max) for randomized waits
TIMEOUT      = 12           # explicit wait timeout (seconds)
SCROLL_PAUSE = 1.0          # pause after scroll (seconds)
