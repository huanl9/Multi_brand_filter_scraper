"""Central configuration for the Baldwin scraper."""

# IO
INPUT_FILE   = "Baldwin/example_Baldwin_input.xlsx"   # <- change path or filename here
OUTPUT_FILE  = "Baldwin/example_Baldwin_output.xlsx"  # <- change path or filename here

# ChromeDriver
CHROMEDRV    = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"  # <- update to your path

# Scraper behavior
MAX_ALTS     = 20
IDLE_DELAY   = (0.5, 1.0)   # random wait range (seconds)
TIMEOUT      = 12           # explicit wait timeout (seconds)
SCROLL_PAUSE = 0.5          # scroll pause (seconds)
