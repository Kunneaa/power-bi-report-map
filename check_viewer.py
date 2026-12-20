"""Exercise the real report layout in a local, isolated browser."""

import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


def check(browser, url, width, layout):
    page = browser.new_page(viewport={"width": width, "height": 960})
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.goto(url)
    tabs = page.locator("#pages button")
    tabs.first.wait_for()
    assert tabs.count() == len(layout)
    boxes = page.locator("#canvas button")
    boxes.first.click()
    # Moving from an empty fragment to #page-1 must preserve selection.
    with page.expect_event("console", predicate=lambda msg: msg.text == "fragment updated"):
        page.evaluate("""() => window.addEventListener('hashchange',
            () => console.log('fragment updated'), {once: true})""")
        tabs.first.click()
    assert page.locator("#canvas .chosen").count() == 1
    for index, source in enumerate(layout):
        tabs.nth(index).click()
        page.wait_for_selector(f'#pages button:nth-child({index+1})[aria-pressed=true]')
        assert boxes.count() == len(source["boxes"])
        for item in boxes.all():
            item.click(timeout=4000)
            assert page.locator("#info").inner_text() == item.get_attribute("title")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.go_back()
    page.wait_for_selector('#pages button:nth-child(4)[aria-pressed=true]')
    assert not errors, errors
    page.close()
    print(f"{width}px passed")


if __name__ == "__main__":
    docs = Path(__file__).resolve().parent / "docs"
    layout = json.loads((docs / "layout.json").read_text())
    handler = partial(SimpleHTTPRequestHandler, directory=str(docs))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        try:
            for width in (320, 768, 1370):
                check(browser, f"http://127.0.0.1:{server.server_port}/", width, layout)
        finally:
            browser.close()
            server.shutdown()
