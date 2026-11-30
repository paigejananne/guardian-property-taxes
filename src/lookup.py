import re
from playwright.sync_api import sync_playwright
import config

# Likely selectors for the Property ID box. The first visible one is used.
ID_INPUT_SELECTORS = [
    "input[name*='propertyid' i]",
    "input[id*='propertyid' i]",
    "input[placeholder*='property id' i]",
    "input[aria-label*='property id' i]",
]


def first_visible(page, selectors):
    for sel in selectors:
        for el in page.locator(sel).all():
            if el.is_visible():
                return el
    return None


def value_after_label(text, labels):
    """Find 'Label: value', 'Label<tab>value', or a label with its value on the next line."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for label in labels:
        want = label.lower()
        for i, line in enumerate(lines):
            low = line.lower()
            if low.rstrip(":").strip() == want:
                if i + 1 < len(lines):
                    return lines[i + 1]
            elif low.startswith(want) and low[len(want):len(want) + 1] in (":", "\t"):
                rest = line[len(label):].lstrip(" :\t")
                if rest:
                    return rest
    return None


def value_from_tables(page, year, header_words):
    """Find the table whose header contains one of header_words and return
    that column's value from the row for `year`."""
    for table in page.locator("table").all():
        rows = [[c.strip() for c in tr.locator("th, td").all_inner_texts()]
                for tr in table.locator("tr").all()]
        col = None
        for r in rows:
            for j, cell in enumerate(r):
                if any(w.lower() in cell.lower() for w in header_words):
                    col = j
                    break
            if col is not None:
                break
        if col is None:
            continue
        for r in rows:
            if str(year) in r and col < len(r):
                return r[col]
    return None


class Searcher:
    """Opens Chrome once and reuses it for every search."""

    def __enter__(self):
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch(
            headless=config.HEADLESS, channel=config.BROWSER_CHANNEL)
        self.page = self.browser.new_page()
        self.page.set_default_timeout(15000)
        return self

    def __exit__(self, *args):
        self.browser.close()
        self._pw.stop()

    def open_id_tab(self):
        tab = self.page.get_by_role("link", name="By ID", exact=True)
        if tab.count() == 0:
            tab = self.page.get_by_text("By ID", exact=True)
        tab.first.click()
        self.page.wait_for_timeout(500)

    def search(self, key):
        """Return {"owner": ..., "address": ..., ...} or None if not found."""
        try:
            return self._search(key)
        except Exception:
            self._save_debug(key)
            raise

    def _search(self, key):
        page = self.page
        page.goto(config.SEARCH_URL, wait_until="networkidle")
        self.open_id_tab()

        box = first_visible(page, ID_INPUT_SELECTORS)
        if box is None:
            raise RuntimeError(
                "Could not find the Property ID box. Run: python src/inspect_site.py")
        box.fill(key)
        box.press("Enter")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1500)

        if re.search(r"no (results|records|properties)|0 results",
                     page.inner_text("body"), re.I):
            return None

        # Open the matching result (a link or a table row containing the ID)
        link = page.locator(f"a:has-text('{key}')")
        row = page.locator(f"tr:has-text('{key}')")
        if link.count():
            link.first.click()
        elif row.count():
            row.first.click()
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1500)

        text = page.inner_text("body")
        data = {}
        for field, labels in config.FIELD_LABELS.items():
            data[field] = value_after_label(text, labels)
        for field, headers in config.VALUE_COLUMNS.items():
            data[field] = value_from_tables(page, config.VALUE_YEAR, headers)

        if all(v is None for v in data.values()):
            return None
        return data

    def _save_debug(self, key):
        try:
            config.DEBUG_DIR.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(config.DEBUG_DIR / f"error_{key}.png"),
                                 full_page=True)
            (config.DEBUG_DIR / f"error_{key}.txt").write_text(
                self.page.inner_text("body"))
        except Exception:
            pass