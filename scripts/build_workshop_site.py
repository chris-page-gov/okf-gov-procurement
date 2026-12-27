"""Stage only the public exercise and a checked, answer-free booklet for GitHub Pages."""

import argparse
from base64 import b64encode
from hashlib import sha256
from pathlib import Path

from build_workshop import build, script_data, viewer
from check_workshop_pack import check_pdf

# Only the WCC sign-in restricted respondent link belongs in the site.
FORM_URL = ("https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id="
            "BqqwiCdZu0uok4nMJxOsgh4BDR32xMRLq8x2PUQsy-xURDhQUTVQOUoxRlowWDZGWjlQWTFLRkpOSy4u")
PUBLIC = {"index.html", "participant-booklet.pdf", ".nojekyll", ".gitattributes"}


def stage(out, booklet):
    # Reject unexpected files, including exported responses. Never copy a folder.
    out.mkdir(parents=True, exist_ok=True)
    for item in out.iterdir():
        if item.name == ".git":
            continue
        if item.name not in PUBLIC or item.is_symlink() or not item.is_file():
            raise ValueError("Use an empty output directory or a dedicated Pages worktree")
    data = build()
    if [data["walkthrough"][i]["focusNode"] for i in (0, 4)] != ["GQ-003", "GQ-008"]:
        raise ValueError("Check that the two cases still match the WCC form")
    check_pdf(booklet, data, False)
    page = viewer(script_data(data), form_url=FORM_URL)
    if page.count(FORM_URL) != 1 or page.count("forms.cloud.microsoft") != 1:
        raise ValueError("Check the WCC participant link")
    page = page.replace("Participant%20booklet.pdf", "participant-booklet.pdf")
    if page.count("<script>") != 1 or page.count("</script>") != 1 or page.count("script-src 'unsafe-inline'") != 1:
        raise ValueError("Review the public script policy before building")
    block = page.split("<script>")[1].split("</script>")[0].encode("utf-8")
    digest = b64encode(sha256(block).digest()).decode("ascii")
    page = page.replace("script-src 'unsafe-inline'", "script-src 'sha256-" + digest + "'")
    if (any(term in page for term in ("/Users/", "file://", "Compare reviews.html", "Facilitator key.pdf",
                                     "localStorage", "sessionStorage", "indexedDB", "sendBeacon", "XMLHttpRequest",
                                     "DesignPage", "Save review", "Download JSON", "createObjectURL",
                                     "<textarea", "type=\"file\"", "type=\"radio\"", "<form ",
                                     "fetch(", "document.cookie", "WebSocket(", "Synthetic test only"))
            or any(term not in page for term in ("connect-src 'none'", "form-action 'none'", "default-src 'none'",
                                                'name="referrer" content="no-referrer"', 'href="participant-booklet.pdf"'))):
        raise ValueError("Public file boundary or browser privacy policy changed")
    assets = {"index.html": page.encode("utf-8"), "participant-booklet.pdf": booklet.read_bytes(),
              ".nojekyll": b"", ".gitattributes": b"*.pdf binary\n*.html text eol=lf\n"}
    for name, content in assets.items():
        (out / name).write_bytes(content)
        print(sha256(content).hexdigest(), name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("booklet", type=Path)
    args = parser.parse_args()
    stage(args.out, args.booklet)
