"""Chromium local smoke tests; no external navigation, all merchant images mocked."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
import shutil
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

@contextmanager
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    worker = Thread(target=httpd.serve_forever, daemon=True)
    worker.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_port}"
    finally:
        httpd.shutdown()

def mock_external(route):
    url = route.request.url
    if url.startswith("http://127.0.0.1:"):
        route.continue_()
    elif "images-na.ssl-images-amazon.com" in url:
        route.fulfill(content_type="image/svg+xml", body='<svg xmlns="http://www.w3.org/2000/svg" width="500" height="500"><rect width="500" height="500" fill="#e4efec"/></svg>')
    else:
        route.abort()

def visible(page):
    return page.locator("#product-grid .product:visible")

def check_sync(page):
    cards = visible(page).evaluate_all("(els)=>els.map(e=>e.id)")
    rows = page.locator("#compare-body tr:visible").evaluate_all("(els)=>els.map(e=>e.dataset.productId)")
    assert cards == rows

def run():
    with server() as base, sync_playwright() as pw:
        chromium = os.environ.get("CHROMIUM_PATH") or shutil.which("chromium")
        browser = pw.chromium.launch(executable_path=chromium or None, args=["--no-sandbox"])
        context = browser.new_context(viewport={"width":1280, "height":900})
        context.route("**/*", mock_external)
        p = context.new_page()
        errors = []
        p.on("pageerror", lambda error: errors.append(str(error)))
        p.goto(base + "/")
        expect(p.locator("#product-grid .product")).to_have_count(30)
        expect(visible(p)).to_have_count(12)
        expect(p.locator("#result-count")).to_contain_text("30件中 12件")
        check_sync(p)
        p.locator("#catalog-more").click()
        expect(visible(p)).to_have_count(24)
        check_sync(p)
        p.locator("#compare-more").click()
        expect(visible(p)).to_have_count(30)
        check_sync(p)
        expect(p.locator("#catalog-more")).to_be_hidden()
        p.locator("#catalog-reset").click()
        expect(visible(p)).to_have_count(12)
        p.get_by_role("button", name="時間・生活の見通し", exact=True).click()
        expect(visible(p)).to_have_count(5)
        check_sync(p)
        p.locator("#catalog-query").fill("ソニック タイマー")
        expect(visible(p)).to_have_count(2)
        check_sync(p)
        p.get_by_role("button", name="支援者", exact=True).click()
        expect(visible(p)).to_have_count(2)
        p.locator("#catalog-query").fill("全く存在しない商品")
        expect(visible(p)).to_have_count(0)
        expect(p.locator("#empty-msg")).to_be_visible()
        expect(p.locator("#compare-empty")).to_be_visible()
        p.locator("#catalog-reset").click()
        expect(visible(p)).to_have_count(12)
        p.locator("#catalog-query").fill("ＬＶ－３０６２")
        expect(visible(p)).to_have_count(1)
        row = p.locator("#compare-body tr:visible").first
        assert "tag=kotobakyouzai-22" in row.locator(".compare-buy").get_attribute("href")
        row.locator(".compare-detail").click()
        expect(p.locator("#product-asin-b07x3tvjm8")).to_be_visible()
        p.goto(base + "/#product-asin-4893094319")
        expect(p.locator("#product-asin-4893094319")).to_be_visible()
        expect(p.locator("#product-asin-4893094319 .source-link")).to_have_attribute("href", "/articles/starter/")
        assert not errors, errors
        print("PASS desktop: 30 static cards, pagination, category/audience/search, Unicode normalization, empty/reset, linked table, deep links")
        context.close()

        nojs = browser.new_context(java_script_enabled=False)
        nojs.route("**/*", mock_external)
        p = nojs.new_page()
        p.goto(base + "/")
        expect(visible(p)).to_have_count(30)
        expect(p.locator("#compare-body tr:visible")).to_have_count(30)
        expect(p.locator("#catalog-controls")).to_be_hidden()
        expect(p.locator("#cat-filters")).to_be_hidden()
        print("PASS no-JS: 30 cards, comparison and purchase links")
        nojs.close()

        mobile = browser.new_context(viewport={"width":390, "height":844}, is_mobile=True, device_scale_factor=2, has_touch=True)
        mobile.route("**/*", mock_external)
        p = mobile.new_page()
        p.goto(base + "/#finder")
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        p.locator("#catalog-query").fill("タイマー")
        check_sync(p)
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        print("PASS mobile: 390px, search, no horizontal overflow")
        mobile.close()
        browser.close()

if __name__ == "__main__":
    run()
