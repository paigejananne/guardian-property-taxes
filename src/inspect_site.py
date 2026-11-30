import sys
import config
from lookup import Searcher, ID_INPUT_SELECTORS, first_visible

key = sys.argv[1] if len(sys.argv) > 1 else "241365"
out = config.DEBUG_DIR
out.mkdir(parents=True, exist_ok=True)


def save(page, name):
    page.screenshot(path=str(out / f"{name}.png"), full_page=True)
    (out / f"{name}.txt").write_text(page.inner_text("body"))
    print("  saved logs/debug/%s.png and .txt" % name)


with Searcher() as s:
    page = s.page
    page.goto(config.SEARCH_URL, wait_until="networkidle")
    s.open_id_tab()

    print("Visible input boxes after clicking 'By ID':")
    for el in page.locator("input").all():
        if el.is_visible():
            print("  id=%r name=%r placeholder=%r" % (
                el.get_attribute("id"), el.get_attribute("name"),
                el.get_attribute("placeholder")))

    box = first_visible(page, ID_INPUT_SELECTORS)
    if box is None:
        print("\nThe Property ID box was NOT found. Send me the list above.")
        sys.exit(1)

    box.fill(key)
    box.press("Enter")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)
    print("\nResults page:")
    save(page, f"results_{key}")

    links = page.locator(f"a:has-text('{key}')")
    print("  links containing the ID:", links.count())
    if links.count():
        links.first.click()
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)
        print("\nProperty page:")
        save(page, f"detail_{key}")

    input("\nPress Enter here to close the browser...")