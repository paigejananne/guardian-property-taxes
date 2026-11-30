import logging
import time

import pandas as pd

import config
from cache import get_cached, save_cached
from compare import clean_for_write, compare_row
from load_data import load_table
from lookup import Searcher

logging.basicConfig(
    filename=config.LOG_FILE, level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def clean_id(raw):
    """241365.0 -> '241365'; blank -> ''."""
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return ""
    if isinstance(raw, float) and raw.is_integer():
        return str(int(raw))
    return str(raw).strip()


def main():
    df = load_table(config.INPUT_FILE).astype(object)
    if config.TEST_ROWS:
        df = df.head(config.TEST_ROWS).copy()

    needed = [config.SEARCH_COLUMN, *config.COMPARE_COLUMNS]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise SystemExit(
            f"These columns are not in your file (check spelling): {missing}\n"
            f"Columns found: {list(df.columns)}")

    df["Status"] = ""
    df["Notes"] = ""
    for col in config.COMPARE_COLUMNS:
        df[f"Site {col}"] = ""
        if config.MODE == "update":
            df[f"Old {col}"] = ""

    with Searcher() as searcher:
        for i, row in df.iterrows():
            key = clean_id(row[config.SEARCH_COLUMN])
            if not key:
                df.at[i, "Status"] = "NO ID"
                continue

            found, site = get_cached(key)
            if not found:
                try:
                    site = searcher.search(key)
                except Exception as e:
                    logging.error("Lookup failed for %s: %s", key, e)
                    df.at[i, "Status"] = "ERROR"
                    df.at[i, "Notes"] = str(e)[:200]
                    print(key, "ERROR:", e)
                    continue
                if site is not None:          # only successful lookups are cached
                    save_cached(key, site)
                time.sleep(config.DELAY_SECONDS)

            status, diffs, unverified = compare_row(row, site)

            for col, field in config.COMPARE_COLUMNS.items():
                if site and site.get(field) is not None:
                    df.at[i, f"Site {col}"] = clean_for_write(site[field])
            if config.MODE == "update":
                for col, new_value in diffs.items():
                    df.at[i, f"Old {col}"] = row[col]
                    df.at[i, col] = clean_for_write(new_value)
            if unverified:
                df.at[i, "Notes"] = "Could not read from site: " + ", ".join(unverified)

            df.at[i, "Status"] = status
            logging.info("%s -> %s", key, status)
            print(key, status)

    df.to_excel(config.OUTPUT_FILE, index=False)
    df[df["Status"] != "OK"].to_csv(config.CHANGES_FILE, index=False)
    print("\n" + df["Status"].value_counts().to_string())
    print("\nDone. Results are in data/output/")


if __name__ == "__main__":
    main()