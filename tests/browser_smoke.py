"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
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
                browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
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
                guide = page.locator("#settlement-link")
                for width in (320, 390, 1280):
                    page.set_viewport_size({"width": width, "height": 844})
                    assert page.locator("#analyse").bounding_box()["y"] < 795
                    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.locator(".guide-link").focus()
                page.keyboard.press("Enter")
                assert page.url.endswith("#settlement-link")
                assert guide.locator("h2").bounding_box()["y"] < 250
                assert "Canadian Anti-Fraud Centre" in guide.inner_text()
                assert "TekSavvy" in guide.inner_text()
                assert page.locator("#input").input_value() == ""
                page.locator("#sample").click()
                assert page.locator("#link-warning").is_visible()
                assert page.locator("#status").evaluate("s=>s===document.activeElement")
                assert "Possible settlement/payment hyperlink" in page.locator("#flags").inner_text()
                with page.expect_download() as download:
                    page.locator("#export").click()
                assert "example.invalid/case/DEMO" in download.value.path().read_text()
                assert page.locator("#results a").count() == 0
                assert "Example Rights Company" in page.locator("#fields").inner_text()
                assert "Possible payment demand" in page.locator("#flags").inner_text()
                requests=[]
                page.on("request", lambda request: requests.append(request.url))
                page.locator("#input").fill("More details: https://example.invalid/demo")
                assert page.locator("#results").is_hidden()
                assert page.locator("#export").is_disabled()
                assert page.locator("#link-warning").is_hidden()
                page.locator("#analyse").click()
                assert page.locator("#link-warning").is_visible()
                assert "No matching phrase" in page.locator("#flags").inner_text()
                assert page.locator("#results a").count() == 0
                page.locator("#input").fill('<img src=x onerror="alert(1)">\nClaimant: Private Test')
                page.locator("#analyse").click()
                assert page.locator("#link-warning").is_hidden()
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
                assert requests == [], requests
                page.locator("#clear").click()
                assert page.locator("#link-warning").is_hidden()
                assert "example.invalid" not in page.locator("body").inner_text()
                page.evaluate("() => { File.prototype.text=()=>new Promise(done=>window.finishRead=done) }")
                page.locator("#file").set_input_files({"name":"sample.txt","mimeType":"text/plain","buffer":b"example"})
                page.locator("#clear").click()
                page.evaluate("finishRead('Claimant: stale text')")
                assert page.locator("#input").input_value() == ""
                assert page.locator("#results").is_hidden()
                plain = browser.new_page(java_script_enabled=False, viewport={"width": 320, "height": 780})
                plain.goto(page.url.split("#")[0]+"#settlement-link")
                assert plain.locator("#settlement-link h2").bounding_box()["y"] < 200
                static_guide = plain.locator("#settlement-link")
                assert "review or correct a notice after forwarding it" in static_guide.inner_text()
                assert "You can still ask your provider" in static_guide.inner_text()
                for section in ("41.25", "41.26"):
                    source = static_guide.get_by_role("link", name="Section " + section, exact=True)
                    assert source.get_attribute("href") == f"https://laws-lois.justice.gc.ca/eng/acts/C-42/section-{section}.html"
                    assert source.get_attribute("rel") == "noreferrer"
                assert plain.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                browser.close()
            print("Browser checks passed: project subpath, sample, clear, safe text and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
