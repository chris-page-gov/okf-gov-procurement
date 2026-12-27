"""Test a built or unzipped workshop offline using optional Playwright and Chromium."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from build_workshop import build


def test_site(path, out):
    data = build()
    url = path.resolve().as_uri()
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, TemporaryDirectory() as tmp:
        browser = pw.chromium.launch()
        context = browser.new_context(offline=True, accept_downloads=True, viewport={"width": 1320, "height": 990})
        p = context.new_page()
        p.set_default_timeout(4000)
        errors, network = [], []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.on("request", lambda req: network.append(req.url) if req.url.startswith(("http:", "https:")) else None)
        p.goto(url + "?step=3")
        assert p.locator("h1").inner_text() == data["walkthrough"][2]["title"]
        p.goto(url)
        p.screenshot(path=out / "case-01.png", full_page=True)
        p.click("#help")
        p.get_by_role("button", name="Close").click()
        p.click("#about")
        assert "Repo Walkthrough" in p.inner_text("#info")
        p.keyboard.press("Escape")
        first = "A test, <b>not markup</b> & £400,103.07"
        for i, s in enumerate(data["walkthrough"]):
            assert p.inner_text("h1") == s["title"] and p.locator(".card").count() == 3
            assert not p.locator("#original").count()
            assert p.locator("#reveal").is_disabled()
            assert len(s["refs"]) == p.locator(".sources a").count()
            p.fill("#answer", first if i == 0 else "Independent answer")
            assert p.locator("#reveal").is_disabled()
            p.fill("#evidence", "A public record")
            if not i:
                p.get_by_role("button", name="Next case").click()
                p.get_by_role("button", name="Previous").click()
                assert p.input_value("#answer") == first
                with p.expect_download() as download:
                    p.click("#save")
                draft = json.loads(download.value.path().read_text())
                assert draft["completed"] == 0 and draft["cases"][0]["answer"] == first
            p.click("#reveal")
            assert p.text_content("#original") == s["gold"]["gold_answer"] and p.locator("#answer").count() == 0
            assert p.locator(".gold a").get_attribute("href").endswith(data["branch"] + "/docs/evaluation/gold-questions.json#L" + str(s["line"]))
            if s["focusNode"] == "GQ-008":
                assert p.inner_text("#hits").startswith("0 of 2")
                p.check("#wide")
                assert p.inner_text("#hits") == "1 of 2 releases match · 020920-2025"
                p.screenshot(path=out / "case-05.png", full_page=True)
            p.locator("input[name=verdict]").nth(i % 4).check()
            assert p.inner_text("#progressText") == f"{i} of 10 reviewed"
            p.fill("#reason", "Synthetic test only")
            assert p.inner_text("#progressText") == f"{i+1} of 10 reviewed"
            if i < 9:
                p.get_by_role("button", name="Next case").click()
        p.click("#results")
        p.select_option("#role", label="Finance")
        with p.expect_download() as download:
            p.click("#download")
        saved = Path(tmp) / "test.json"
        download.value.save_as(saved)
        x = json.loads(saved.read_text())
        assert x["completed"] == 10 and x["role"] == "Finance"
        assert [c["id"] for c in x["cases"]] == [s["focusNode"] for s in data["walkthrough"]]
        p.reload()
        assert p.inner_text("#progressText") == "0 of 10 reviewed"
        p.click("#results")
        p.set_input_files("#load", saved)
        p.get_by_text("10 of 10 reviewed", exact=True).first.wait_for(state="attached")
        assert p.input_value("#role") == "Finance"
        x["version"] = "wrong"
        saved.write_text(json.dumps(x))
        p.set_input_files("#load", saved)
        p.locator("#error").wait_for(state="visible")
        assert p.inner_text("#progressText") == "10 of 10 reviewed"
        p.click('#info button[data-go="0"]')
        assert p.locator(".proof").first.inner_text() == first and not p.locator(".proof b").count()
        p.set_viewport_size({"width": 375, "height": 812})
        for i in range(10):
            p.select_option("#jump", str(i))
            assert p.inner_text("h1") == data["nodes"][i]["label"]
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if i == 2:
                p.screenshot(path=out / "mobile.png")
        p.set_viewport_size({"width": 1250, "height": 1000})
        p.goto(path.resolve().with_name("Compare reviews.html").as_uri())
        good = Path(tmp) / "first.json"
        other = Path(tmp) / "second.json"
        second_save = Path(tmp) / "third.json"
        x["version"] = data["version"]
        good.write_text(json.dumps(x))
        x["reviewId"] = "0" * 32
        x["cases"][0]["verdict"] = "Revise"
        x["cases"][1]["reason"] = ""
        x["cases"][2] = draft["cases"][2]
        other.write_text(json.dumps(x))
        second_save.write_text(json.dumps(x))
        p.set_input_files("#files", [good, other, saved])
        p.get_by_text("2 review files included").wait_for()
        assert "incompatible" in p.inner_text("#issue")
        assert p.locator("#counts tr").nth(0).locator("td").all_inner_texts() == ["2 / 2","1","1","0","0","0","0"]
        assert p.locator("#counts tr").nth(1).locator("td").all_inner_texts()[-2:] == ["1", "0"]
        assert p.locator("#counts tr").nth(2).locator("td").all_inner_texts()[-2:] == ["0", "1"]
        assert "Different verdicts" in p.locator("summary").first.inner_text()
        p.click("#expand")
        assert first in p.locator("article").first.inner_text()
        p.screenshot(path=out / "compare.png")
        p.set_input_files("#files", [good, other, second_save])
        p.get_by_text("1 review file included").wait_for()
        assert "repeated" in p.inner_text("#issue")
        p.click("#clear")
        assert not p.locator("article").count() and "No reviews" in p.inner_text("#summary")
        assert not errors and not network, (errors, network)
        browser.close()
        print("PASS • 10 cases, blind answers, exact Gold text, links, two search modes, partial and full saves, "
              "restore, version rejection, safe text, 375 px width, comparison, duplicates, no external requests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("out", type=Path, help="Folder for synthetic review screenshots")
    args = parser.parse_args()
    test_site(args.site, args.out)
