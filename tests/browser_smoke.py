"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                initial=[]
                page.on("request", lambda request: initial.append(request.url))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                assert all(request.startswith(f"http://127.0.0.1:{server.server_port}/example-tool/") for request in initial)
                # These destinations are ordinary links. No site-wide scripts run on this page.
                nav = page.locator('nav.explore')
                assert nav.is_visible()
                assert nav.locator('a[rel="noreferrer"]').evaluate_all(
                    "links => links.map(a => a.getAttribute('href'))") == ['/#hero-search', '/facts/', '/browserreceipt/']
                assert page.locator('script[src^="/assets/"]').count() == 0
                page.locator("#sample").click()
                assert "Example Rights Company" in page.locator("#fields").inner_text()
                assert "Possible payment demand" in page.locator("#flags").inner_text()
                requests=[]
                page.on("request", lambda request: requests.append(request.url))
                page.locator("#input").fill('<img src=x onerror="alert(1)">\nClaimant: Private Test')
                page.locator("#analyse").click()
                assert "Private Test" in page.locator("#fields").inner_text()
                assert page.locator("img").count() == 0
                assert page.evaluate("Object.keys(localStorage).length") == 0
                assert requests == [], requests
                page.locator("#clear").click()
                assert page.locator("#input").input_value() == ""
                assert page.locator("#results").is_hidden()
                page.locator("#sample").click()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, sample, clear, safe text and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
