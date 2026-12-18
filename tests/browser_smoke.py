"""Local Chromium smoke tests; external services are mocked, never clicked."""
from contextlib import contextmanager
import os
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

@contextmanager
def server():
    httpd=ThreadingHTTPServer(("127.0.0.1",0),partial(QuietHandler,directory=str(ROOT)))
    t=Thread(target=httpd.serve_forever,daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_port}"
    finally:
        httpd.shutdown()

def mock_external(route):
    url=route.request.url
    if "images-na.ssl-images-amazon.com" in url:
        route.fulfill(content_type="image/svg+xml",body='<svg xmlns="http://www.w3.org/2000/svg" width="500" height="500"><rect width="500" height="500" fill="#fae3a1"/><rect x="100" y="100" width="300" height="300" fill="#0e5a63"/></svg>')
    elif url.startswith("http://127.0.0.1:"):
        route.continue_()
    else:
        route.abort()

def run():
    with server() as base, sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None,args=["--no-sandbox"])
        context=browser.new_context(viewport={"width":1280,"height":900})
        context.route("**/*",mock_external)
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda err: errors.append(str(err)))
        page.goto(base+"/")
        expect(page.locator("#product-grid .product:visible")).to_have_count(8)
        expect(page.locator("#compare-body tr")).to_have_count(8)
        page.get_by_role("button",name="視覚支援", exact=True).click()
        expect(page.locator("#product-grid .product:visible")).to_have_count(1)
        page.get_by_role("button",name="保護者向けの本", exact=True).click()
        page.get_by_role("button",name="支援者", exact=True).click()
        expect(page.locator("#empty-msg")).to_be_visible()
        page.locator('#compare-body a[href="#product-ekado100"]').click()
        expect(page.locator("#product-grid .product:visible")).to_have_count(8)
        expect(page.locator("#product-ekado100")).to_be_visible()
        page.locator('a[href="/articles/toys/"]').click()
        expect(page.locator("h1")).to_contain_text("おもちゃ")
        expect(page.locator(".pick")).to_have_count(5)
        expect(page.locator('#references')).to_be_visible()
        page.locator('a[href="/articles/picture-books/"]').click()
        expect(page.locator("h1")).to_contain_text("絵本")
        expect(page.locator(".pick")).to_have_count(5)
        page.goto(base+"/tools/revenue/")
        page.locator("#sim-rate").select_option("0.08")
        expect(page.locator("#sim-amount")).to_have_text("7,200円")
        assert not errors, errors
        print("PASS desktop: filter, empty, comparison reset, article routes, simulator, no JS errors")
        context.close()

        nojs=browser.new_context(java_script_enabled=False)
        nojs.route("**/*",mock_external)
        p=nojs.new_page()
        p.goto(base+"/")
        expect(p.locator("#product-grid .product:visible")).to_have_count(8)
        expect(p.locator("#compare-body tr")).to_have_count(8)
        expect(p.locator("#cat-filters")).to_be_hidden()
        print("PASS no-JavaScript: static cards, table, purchase links")
        nojs.close()

        mobile=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,device_scale_factor=2,has_touch=True)
        mobile.route("**/*",mock_external)
        p=mobile.new_page()
        for url in ["/","/articles/toys/","/articles/picture-books/","/privacy/","/contact/","/tools/revenue/"]:
            p.goto(base+url)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), url
            expect(p.locator("h1")).to_be_visible()
        p.goto(base+"/#finder")
        expect(p.locator("#product-ekado100")).to_be_visible()
        p.locator("#product-ekado100").scroll_into_view_if_needed()
        img=p.locator("#product-ekado100 img")
        assert img.evaluate("(el)=>{const r=el.getBoundingClientRect(), p=el.parentElement.getBoundingClientRect();return r.height<=p.height+1 && r.width<=p.width+1}")
        print("PASS mobile 390px: six pages no horizontal overflow; product image fits")
        mobile.close()

        # Test opt-in with a fake GA ID and intercept every Google request.
        a=browser.new_context()
        requests=[]
        def mock_ga(route):
            if route.request.url.endswith("/assets/config.js"):
                route.fulfill(content_type="text/javascript",body='window.KOTOBA_CONFIG={ga4MeasurementId:"G-TEST123"}')
            elif "googletagmanager.com/gtag/js" in route.request.url:
                requests.append(route.request.url)
                route.fulfill(content_type="text/javascript",body="/* mocked GA */")
            else:
                mock_external(route)
        a.route("**/*",mock_ga)
        p=a.new_page()
        p.goto(base+"/")
        expect(p.get_by_role("button",name="同意する",exact=True)).to_be_visible()
        assert not requests
        p.get_by_role("button",name="同意しない",exact=True).click()
        p.reload()
        assert not requests
        p.goto(base+"/privacy/")
        p.locator("#analytics-reset").click()
        expect(p.get_by_role("button",name="同意する",exact=True)).to_be_visible()
        p.get_by_role("button",name="同意する",exact=True).click()
        expect(p.locator("#analytics-status")).to_contain_text("同意済み")
        p.wait_for_function("window.dataLayer && window.dataLayer.length>=3")
        assert p.evaluate("Array.from(window.dataLayer).some(x=>x[0]==='event'&&x[1]==='page_view')")
        p.goto(base+"/")
        assert p.evaluate("localStorage.getItem('kotoba-analytics-consent')==='yes'")
        # Prevent external navigation. Dispatch a real click on a link in an isolated context.
        p.evaluate("document.addEventListener('click',e=>{if(e.target.closest('a[data-asin]'))e.preventDefault();},true)")
        p.locator('[data-placement="finder-button"]').first.click()
        assert p.evaluate("Array.from(window.dataLayer).some(x=>x[0]==='event'&&x[1]==='affiliate_click'&&x[2].asin==='486362865X')")
        print("PASS analytics mock: no GA before consent / after refusal; consent and click event")
        a.close()
        browser.close()

if __name__=="__main__":
    run()
