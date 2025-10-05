# Multi-Brand Automotive Filter Scrapers

This repository contains **six site-specific Selenium scrapers** for automotive filter cross‑references:

- `Baldwin/`
- `Fram/`
- `Luberfiner/`
- `Purolator/`
- `PremiumGuard/`
- `Wix/`

Each brand folder is a self-contained Python package with the same professional layout:
```
<Brand>/
├─ __init__.py
├─ config.py          # Excel input/output paths + ChromeDriver path
├─ driver_setup.py    # Selenium setup (stealth flags, headless toggle)
├─ scraper.py         # Site-specific parsing logic
├─ utils.py           # small helpers (sleep, widening columns, saving)
└─ runner.py          # entrypoint: reads Excel, scrapes, writes Excel
```
**Example input and output Excel files live inside each brand folder.**

---

## Prerequisites

- Python 3.8+
- Google Chrome (matching ChromeDriver)
- ChromeDriver (matching your Chrome version)

Install Python dependencies:
```bash
pip install -r requirements.txt
```

> If you use virtual environments, create/activate it before installing requirements.

---

## Configuration

Within each brand folder, open `config.py` and set:
- `INPUT_FILE` / `OUTPUT_FILE` (Excel `.xlsx` paths; example files are already present inside each folder)
- `CHROMEDRIVER_PATH` (absolute path to your `chromedriver.exe`)

Example:
```python
CHROMEDRIVER_PATH = r"D:/chromdriver141/chromedriver-win64/chromedriver.exe"
INPUT_FILE  = "<Brand>/<example_input>.xlsx"
OUTPUT_FILE = "<Brand>/<example_output>.xlsx"
```

> Keep paths relative to the repository root if you plan to run with `python -m <Brand>.runner` from the root.

---

## How to Run

From the repository root, execute any brand module:
```bash
python -m Baldwin.runner
python -m Fram.runner
python -m Luberfiner.runner
python -m Purolator.runner
python -m PremiumGuard.runner
python -m Wix.runner
```

The runners read the **third column** in the input Excel (commonly `InterchangePN`) and write results into the brand-specific output Excel preserving the agreed schema:
- `Product, PartNumber, InterchangePN, Brand_1, Source`
- followed by `Cross_1, Brand_1, Cross_2, Brand_2, …` (exact width depends on the brand; usually up to 20 pairs)

---

## ChromeDriver Notes

1. Check your Chrome version by visiting `chrome://version` in Chrome.
2. Download the **matching** ChromeDriver build and set `CHROMEDRIVER_PATH` accordingly.
3. If versions mismatch you will see `session not created: This version of ChromeDriver only supports Chrome version ...` — update either Chrome or ChromeDriver so they match.

---

## Good Practices

- Respect each website’s Terms of Service and `robots.txt`.
- Keep delays/randomized waits enabled to reduce bot detection.
- Commit only code and **small example Excel files**; avoid pushing large proprietary datasets.

---

## Repository Structure

Only these files live at the repository root:
- `README.md` (this document)
- `requirements.txt`
- `.gitignore`
- `LICENSE` (MIT by default)

All brand-specific code and example Excel files remain inside their corresponding folders.

---

## License

This project is licensed under the MIT License. See `LICENSE` for details.
