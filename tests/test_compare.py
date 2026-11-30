import sys
from pathlib import Path

# Lets this file find the code in src/, wherever you run it from
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config
from compare import clean_for_write, compare_row, normalize, values_match

# ---------- normalize: makes two values comparable ----------
assert normalize(" $1,200 ") == "1200"
assert normalize(59063.0) == "59063"            # your file stores numbers as 59063.0
assert normalize("7,875") == "7875"
assert normalize(12.5) == "12.5"
assert normalize("SMITH   John") == "smith john"
assert normalize("#2legit, LLC") == "2legit llc"
assert normalize("#2LEGIT LLC") == "2legit llc"
assert normalize(None) == ""
assert normalize(float("nan")) == ""            # an empty Numbers cell

# ---------- values_match: yes/no for one field ----------
assert values_match("appraised_value", 59063.0, "$59,063")
assert not values_match("appraised_value", 59063.0, "$61,000")
assert values_match("sqft", 7875.0, "7,875")
assert not values_match("sqft", 7875.0, "7,000")
assert values_match("owner", "#2legit, LLC", "#2LEGIT LLC")
assert values_match("owner", "Smith John", "John Smith")       # word order ignored
assert not values_match("owner", "Smith John", "Garcia Maria")
assert values_match("address", "Furman Ave", "Furman Ave Corpus Christi TX 78404")
assert not values_match("neighborhood", "S3171", "S3172")      # no fuzzy matching here
assert not values_match("owner", None, "Smith")                # blank vs a value
assert values_match("owner", None, None)                       # both blank

# ---------- clean_for_write: tidy values for the output file ----------
assert clean_for_write("$59,063") == 59063
assert clean_for_write("7,875.5") == 7875.5
assert clean_for_write("Smith") == "Smith"
assert clean_for_write(None) is None

# ---------- compare_row: the verdict for one property ----------
config.COMPARE_COLUMNS = {
    "Owner": "owner",
    "Sq Ft": "sqft",
    "Value": "appraised_value",
}
config.MODE = "validate"

row = {"Owner": "#2legit, LLC", "Sq Ft": 7875.0, "Value": 59063.0}

site_ok = {"owner": "#2LEGIT LLC", "sqft": "7,875", "appraised_value": "$59,063"}
assert compare_row(row, site_ok) == ("OK", {}, [])

site_bad = {"owner": "#2LEGIT LLC", "sqft": "7,875", "appraised_value": "$61,000"}
status, diffs, unverified = compare_row(row, site_bad)
assert status == "MISMATCH"
assert diffs == {"Value": "$61,000"}
assert unverified == []

config.MODE = "update"
assert compare_row(row, site_bad)[0] == "UPDATED"
config.MODE = "validate"

# A field the website lookup could not read is reported, not counted as a mismatch
site_missing = {"owner": "#2LEGIT LLC", "sqft": None, "appraised_value": "$59,063"}
assert compare_row(row, site_missing) == ("OK", {}, ["sqft"])

# Property not found on the website
assert compare_row(row, None) == ("NOT FOUND", {}, [])

print("All compare tests passed")