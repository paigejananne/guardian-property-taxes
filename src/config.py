from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# ---------- files ----------
INPUT_FILE = BASE / "data/input/property_tax_dummy_file.numbers"
OUTPUT_FILE = BASE / "data/output/properties_validated.xlsx"
CHANGES_FILE = BASE / "data/output/changes_report.csv"
CACHE_DB = BASE / "cache/lookups.db"
LOG_FILE = BASE / "logs/run.log"
DEBUG_DIR = BASE / "logs/debug"

# ---------- how it runs ----------
# "validate" = flag differences, never change your values
# "update"   = replace your values with the website's (old value kept in "Old ..." column)
MODE = "validate"
TEST_ROWS = 5            # set to None to run every row
DELAY_SECONDS = 2
HEADLESS = False         # False = you can watch the browser
BROWSER_CHANNEL = "chrome"   # uses the Chrome installed on your Mac

# ---------- website ----------
SEARCH_URL = "https://esearch.nuecescad.net/"
VALUE_YEAR = 2025        # which year's row to read from the website's value table

# ---------- your spreadsheet ----------
SEARCH_COLUMN = "Property ID"

# {your spreadsheet column: field name the website lookup returns}
COMPARE_COLUMNS = {
    "Owner": "owner",
    "Address": "address",
    "Neighborhood": "neighborhood",
    "Sq Ft": "sqft",
    "2025 NCAD Appraised Value": "appraised_value",
}

# ---------- where to find each field on the property page ----------
# Label text as the website shows it. The first label that matches wins.
FIELD_LABELS = {
    "owner": ["Owner Name", "Name"],
    "address": ["Property Address", "Situs Address", "Address"],
    "neighborhood": ["Neighborhood Code", "Neighborhood"],
    "sqft": ["Land Size", "Living Area", "Square Feet"],
}

# Fields read from the website's value-history table.
# The words are part of the column header text in that table.
VALUE_COLUMNS = {
    "appraised_value": ["Appraised"],
}

# Fuzzy matching so "#2legit, LLC" still matches "#2LEGIT LLC".
# (scoring method, minimum score out of 100)
FUZZY = {
    "owner": ("token_set", 90),
    "address": ("partial", 90),
}

for _folder in (INPUT_FILE.parent, OUTPUT_FILE.parent, CACHE_DB.parent,
                LOG_FILE.parent, DEBUG_DIR):
    _folder.mkdir(parents=True, exist_ok=True)