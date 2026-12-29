"""Verify the public WCC review, intercepting the link to Microsoft Forms without submitting."""

import argparse
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import sync_playwright

from build_workshop import build

SITE = "https://chris-page-gov.github.io/okf-gov-procurement/"
FEEDBACK = (
    "https://forms.cloud.microsoft/Pages/ResponsePage.aspx?"
    "id=BqqwiCdZu0uok4nMJxOsgh4BDR32xMRLq8x2PUQsy-xURDhQUTVQOUoxRlowWDZGWjlQWTFLRkpOSy4u"
)


def check(folder, output, live):
    url = SITE if live else (folder / "index.html").resolve().as_uri()
    output.mkdir(parents=True, exist_ok=True)
    data = build()
    errors, requests = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(service_workers="block", viewport={"width": 1366, "height": 900})
        ctx.set_default_timeout(6000)
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        ctx.on("request", lambda req: requests.append(req.url) if req.url.startswith(("http:", "https:")) else None)
        response = page.goto(url, wait_until="load", timeout=30000)
        assert response and response.ok and page.url == url
        actual = response.body()
        assert actual == (folder / "index.html").read_bytes(), "Page differs from the reviewed build"
        assert page.get_by_role("heading", level=1).inner_text() == "Counting spend"
        assert page.locator("footer a").last.get_attribute("href") == "participant-booklet.pdf"
        if live:
            pdf = ctx.request.get(urljoin(url, "participant-booklet.pdf"), timeout=30000)
            assert pdf.ok and pdf.body() == (folder / "participant-booklet.pdf").read_bytes()
        print("Verified", url, sha256(actual).hexdigest())
        page.screenshot(path=output / "start.png", full_page=True)

        # The public page is a display-only walkthrough: no response controls,
        # saved-response controls, or response formats are exposed.
        assert page.locator("input, textarea").count() == 0
        assert page.locator("select:not(#jump)").count() == 0
        assert page.get_by_text("JSON", exact=False).count() == 0
        assert page.get_by_role("button", name="Export", exact=False).count() == 0
        assert page.get_by_role("button", name="Import", exact=False).count() == 0
        assert page.locator("#privacy").is_visible()
        page.click("#privacy")
        assert "IP address" in page.inner_text("#info")
        page.click("#close")

        assert requests == ([url] if live else []), "Unexpected request during initial load"
        external_before_forms = list(requests)

        def reveal_case(number):
            assert page.locator("#reveal").is_enabled(), f"case {number}: reveal should need no input"
            page.click("#reveal")
            gold = data["walkthrough"][number - 1]["gold"]["gold_answer"]
            assert page.locator("#original").inner_text() == gold
            feedback = page.locator("a#feedback")
            assert feedback.is_visible(), f"case {number}: feedback link not visible after reveal"
            assert feedback.get_attribute("href") == FEEDBACK
            assert feedback.get_attribute("target") == "_blank"
            assert feedback.get_attribute("referrerpolicy") == "no-referrer"
            assert not page.locator('textarea, input:not(#wide), form, [download]').count()
            page.locator(".handover").screenshot(path=output / f"case-{number}-feedback.png")
            rel = set((feedback.get_attribute("rel") or "").lower().split())
            assert {"noopener", "noreferrer"}.issubset(rel)
            return feedback

        reveal_case(1)
        assert page.locator("#to5").is_visible()
        page.click("#to5")
        assert page.url == url + "#step=5"
        feedback = reveal_case(5)
        assert page.inner_text("#hits").startswith("0 of 2")
        page.check("#wide")
        assert page.inner_text("#hits") == "1 of 2 releases match · 020920-2025"
        assert page.locator("#feedback").is_visible()  # still in the revealed case

        # The only external navigation is an explicit, mocked click on Forms.
        form_requests = []

        def mock_forms(route):
            form_requests.append((route.request.method, route.request.url, route.request.headers))
            route.fulfill(status=200, content_type="text/html", body="<title>Mock Forms</title>")

        assert requests == external_before_forms, "Unexpected external request before choosing Forms"
        ctx.route(FEEDBACK, mock_forms)
        with page.expect_popup() as popup_info:
            feedback.click()
        popup = popup_info.value
        popup.wait_for_load_state("load")
        assert popup.url == FEEDBACK
        assert len(form_requests) == 1
        method, form_url, headers = form_requests[0]
        assert method == "GET" and form_url == FEEDBACK
        assert "referer" not in headers
        assert requests == external_before_forms + [FEEDBACK]
        popup.close()
        ctx.unroute(FEEDBACK, mock_forms)

        assert not ctx.cookies()
        if live:
            assert page.evaluate("localStorage.length + sessionStorage.length") == 0
            assert page.evaluate("indexedDB.databases().then(d=>d.length)") == 0
        # All eight discussion cases retain the evidence but have no WCC form.
        for i, s in enumerate(data["walkthrough"]):
            if i in (0, 4):
                continue
            page.locator(f'#nav [data-go="{i}"]').click()
            assert page.url == url + f"#step={i + 1}"
            assert page.inner_text("h1") == s["title"]
            assert not page.locator("#original, #feedback").count()
            page.click("#reveal")
            assert page.inner_text("#original") == s["gold"]["gold_answer"]
            assert not page.locator("#feedback, textarea, input, form, [download]").count()
        assert requests == external_before_forms + [FEEDBACK]

        # Direct links need to work on a phone even before the first case is opened.
        narrow = ctx.new_page()
        narrow.on("pageerror", lambda e: errors.append(str(e)))
        narrow.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        narrow.set_viewport_size({"width": 375, "height": 812})
        narrow.goto(url + "#step=5", wait_until="load", timeout=30000)
        assert narrow.url == url + "#step=5"
        assert urlsplit(narrow.url).query == ""
        assert narrow.locator("#reveal").is_enabled()
        assert narrow.locator("#original").count() == 0
        assert narrow.locator("#feedback").count() == 0
        assert narrow.evaluate("document.documentElement.scrollWidth<=innerWidth")
        narrow.screenshot(path=output / "case-5-mobile.png", full_page=True)
        narrow.click("#reveal")
        assert narrow.locator("#original").inner_text() == data["walkthrough"][4]["gold"]["gold_answer"]
        assert narrow.locator("a#feedback").get_attribute("href") == FEEDBACK
        assert narrow.evaluate("document.documentElement.scrollWidth<=innerWidth")
        narrow.locator(".handover").screenshot(path=output / "case-5-mobile-feedback.png")
        narrow.select_option("#jump", "0")
        assert narrow.url == url + "#step=1"
        narrow.click("#reveal")
        assert narrow.locator("a#feedback").get_attribute("href") == FEEDBACK
        narrow.click("#to5")
        assert narrow.locator("a#feedback").is_visible()
        assert urlsplit(narrow.url).query == ""
        assert not errors, errors
        browser.close()
        print("PASS • display-only cases, deep link, feedback link, PDF, privacy, mobile, no pre-click external requests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path, help="Synthetic screenshot folder outside the site")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.folder.resolve() in [args.output.resolve(), *args.output.resolve().parents]:
        parser.error("Keep test images outside the site")
    check(args.folder, args.output, args.live)
