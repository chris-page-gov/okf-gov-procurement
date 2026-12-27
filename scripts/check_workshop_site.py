"""Exercise the two invited cases at a staged or deployed site with synthetic data only."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

from build_workshop import build

SITE = "https://chris-page-gov.github.io/okf-gov-procurement/"


def check(folder, output, live):
    url = SITE if live else (folder / "index.html").resolve().as_uri()
    output.mkdir(parents=True, exist_ok=True)
    data = build()
    errors, requests = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(accept_downloads=True, service_workers="block", viewport={"width": 1366, "height": 900})
        ctx.set_default_timeout(6000)
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        ctx.on("request", lambda req: requests.append(req.url) if req.url.startswith(("http:", "https:")) else None)
        response = page.goto(url, wait_until="load", timeout=30000)
        assert response.ok and page.url == url
        actual = response.body()
        assert actual == (folder / "index.html").read_bytes(), "Page differs from the reviewed build"
        assert page.get_by_role("heading", level=1).inner_text() == "Counting spend"
        assert page.locator("footer a").last.get_attribute("href") == "participant-booklet.pdf"
        if live:
            pdf = ctx.request.get(urljoin(url, "participant-booklet.pdf"), timeout=30000)
            assert pdf.ok and pdf.body() == (folder / "participant-booklet.pdf").read_bytes()
        print("Verified", url, sha256(actual).hexdigest())
        page.screenshot(path=output / "start.png", full_page=True)
        page.click("#privacy")
        assert "IP address" in page.inner_text("#info")
        page.click("#close")
        # Stop any unexpected outgoing request before entering the first answer.
        attempts = []

        def block(route):
            attempts.append(route.request.method)
            route.abort()

        ctx.route("**/*", block)
        initial = list(requests)
        for num in (1, 5):
            s = data["walkthrough"][num-1]
            assert page.inner_text("h1") == s["title"]
            assert page.locator("#reveal").is_disabled()
            assert page.locator("#original").count() == 0
            page.fill("#answer", "Local sample answer " + str(num))
            page.fill("#evidence", "Synthetic evidence")
            page.click("#reveal")
            assert page.text_content("#original") == s["gold"]["gold_answer"]
            if num == 5:
                assert page.inner_text("#hits").startswith("0 of 2")
                page.check("#wide")
                assert "1 of 2 releases match · 020920-2025" == page.inner_text("#hits")
            page.get_by_label("Revise", exact=True).check()
            page.fill("#reason", "Local sample reason " + str(num))
            if num == 1:
                page.click("#to5")
                assert page.url == url + "#step=5"
        assert page.inner_text("#progressText") == "2 of 10 reviewed"
        page.click("#results")
        page.select_option("#role", label="Procurement")
        with page.expect_download() as download:
            page.click("#download")
        file = download.value.path()
        saved = json.loads(file.read_text())
        assert saved["completed"] == 2 and saved["version"] == data["version"]
        assert [r["id"] for r in saved["cases"] if r["complete"]] == ["GQ-003", "GQ-008"]
        assert all(saved["cases"][k-1]["answer"] == "Local sample answer " + str(k) for k in (1, 5))
        page.click("#close")
        page.click("#to1")
        assert page.url == url + "#step=1" and page.locator(".proof").first.inner_text() == "Local sample answer 1"
        page.click("#results")
        page.set_input_files("#load", file)
        page.locator("#info .reviewrow").first.wait_for()
        page.wait_for_timeout(300)
        assert not attempts and requests == initial, "Unexpected request while entering or saving answers"
        assert not ctx.cookies()
        if live:
            assert page.evaluate("localStorage.length + sessionStorage.length") == 0
            assert page.evaluate("indexedDB.databases().then(d=>d.length)") == 0
        ctx.unroute("**/*", block)
        page.set_viewport_size({"width": 375, "height": 812})
        page.reload()
        assert page.inner_text("#count") == "0 / 10" and page.input_value("#answer") == ""
        page.select_option("#jump", "4")
        page.reload()
        assert page.inner_text("h1") == data["walkthrough"][4]["title"]
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.screenshot(path=output / "case-5-mobile.png", full_page=True)
        ctx.route("**/*", block)
        page.click("#help")
        page.set_input_files("#load", file)
        page.locator("#role").wait_for()
        assert page.input_value("#role") == "Procurement"
        page.click('#info button[data-go="4"]')
        assert page.locator(".proof").first.inner_text() == "Local sample answer 5"
        assert page.inner_text("#count") == "2 / 10"
        assert not attempts and not errors, (attempts, errors)
        browser.close()
        print("PASS • 1 to 5, verdicts, local export, reload, restore, mobile, no response requests or page errors")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path, help="Synthetic screenshot folder outside the site")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.folder.resolve() in [args.output.resolve(), *args.output.resolve().parents]:
        parser.error("Keep test images outside the site")
    check(args.folder, args.output, args.live)
