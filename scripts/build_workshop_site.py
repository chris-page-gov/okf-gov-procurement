"""Stage only the public exercise and a checked, answer-free booklet for GitHub Pages."""

import argparse
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from build_workshop import build, write_pages
from check_workshop_pack import check_pdf

PUBLIC = {"index.html", "participant-booklet.pdf", ".nojekyll", ".gitattributes"}


def stage(out, booklet):
    # Reject unexpected files, including exported responses. Never copy a folder.
    out.mkdir(parents=True, exist_ok=True)
    for item in out.iterdir():
        if item.name == ".git":
            continue
        if item.name not in PUBLIC or item.is_symlink() or not item.is_file():
            raise ValueError("Use an empty output directory or a dedicated Pages worktree")
    check_pdf(booklet, build(), False)
    with TemporaryDirectory() as td:
        write_pages(Path(td))
        page = (Path(td) / "Start here.html").read_text(encoding="utf-8")
    page = page.replace("Participant%20booklet.pdf", "participant-booklet.pdf")
    if page.count("<script>") != 1 or page.count("</script>") != 1 or page.count("script-src 'unsafe-inline'") != 1:
        raise ValueError("Review the public script policy before building")
    block = page.split("<script>")[1].split("</script>")[0].encode("utf-8")
    digest = b64encode(sha256(block).digest()).decode("ascii")
    page = page.replace("script-src 'unsafe-inline'", "script-src 'sha256-" + digest + "'")
    if (any(term in page for term in ("/Users/", "file://", "Compare reviews.html", "Facilitator key.pdf",
                                     "localStorage", "sessionStorage", "indexedDB", "sendBeacon", "XMLHttpRequest",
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
