import re
from rapidfuzz import fuzz
import config

_NUMBER = re.compile(r"-?\d+(\.\d+)?")


def _as_number(text):
    cleaned = re.sub(r"[$,\s]", "", text)
    return float(cleaned) if _NUMBER.fullmatch(cleaned) else None


def normalize(value):
    """Make two values comparable: numbers become plain numbers, text becomes
    lowercase letters and digits with single spaces."""
    if value is None or value != value:      # None or NaN
        return ""
    text = str(value).strip()
    num = _as_number(text)
    if num is not None:
        return str(int(num)) if num.is_integer() else str(round(num, 4))
    text = re.sub(r"[^a-z0-9 ]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def values_match(field, mine, site):
    a, b = normalize(mine), normalize(site)
    if a == b:
        return True
    if not a or not b:
        return False
    rule = config.FUZZY.get(field)
    if rule:
        scorer = {"token_set": fuzz.token_set_ratio,
                  "partial": fuzz.partial_ratio}[rule[0]]
        return scorer(a, b) >= rule[1]
    return False


def clean_for_write(value):
    """Turn '$59,063' into 59063 so Excel stores a number."""
    if value is None:
        return value
    num = _as_number(str(value))
    if num is None:
        return value
    return int(num) if num.is_integer() else num


def compare_row(row, site):
    """Returns (status, differences, unverified_fields)."""
    if site is None:
        return "NOT FOUND", {}, []
    diffs, unverified = {}, []
    for col, field in config.COMPARE_COLUMNS.items():
        site_value = site.get(field)
        if site_value is None:
            unverified.append(field)       # website value could not be read
            continue
        if not values_match(field, row[col], site_value):
            diffs[col] = site_value
    if not diffs:
        return "OK", diffs, unverified
    return ("UPDATED" if config.MODE == "update" else "MISMATCH"), diffs, unverified