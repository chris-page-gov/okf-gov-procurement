"""Check ZIP membership and PDF content with Poppler on a locally built workshop."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

from build_workshop import BASE, build


def normal(text):
    return re.sub(r"\s+", "", text).replace("−", "-").replace("’", "'")


def require(test, context):
    if not test:
        raise ValueError("Check workshop output for " + context)


def check_pdf(path, data, key):
    pages = subprocess.check_output(["pdftotext", str(path), "-"]).decode().strip().split("\f")
    require(len(pages) == 11, path.name)
    links = subprocess.check_output(["pdfinfo", "-url", str(path)]).decode().splitlines()
    rows = (BASE / "gold-questions.json").read_text(encoding="utf-8").splitlines()
    for s, page in zip(data["walkthrough"], pages[1:]):
        qid = s["focusNode"]
        g = s["gold"]
        require(qid in page and normal(s["title"]) in normal(page) and data["version"] in page, qid)
        require('"id": "' + qid + '"' in rows[s["line"] - 1], qid)
        expected = [url for _, url in s["refs"]]
        if key:
            expected.append("https://github.com/" + data["repo"] + "/blob/" + data["branch"] +
                            "/docs/evaluation/gold-questions.json#L" + str(s["line"]))
            texts = [g["question"], g["gold_answer"], s["caseAnswer"], s["challenge"]]
        else:
            require(all(normal(i["gold"]["gold_answer"]) not in normal(page) for i in data["walkthrough"]), qid)
            texts = [s["narration"], *[v for row in s["rows"] for v in row]]
        for url in expected:
            require(any(line.split()[0] == str(s["step"] + 1) and line.endswith(url)
                        for line in links if line.strip()), qid + " link " + url)
        for text in texts:
            require(normal(text) in normal(page), qid + " text " + text)
    print(path.name, "11 pages checked against case text, evidence links and Gold boundaries")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    dest = parser.parse_args().out
    data = build()
    parts = ["Start here.html", "Participant booklet.pdf", "Read me.txt"]
    full = parts + ["Compare reviews.html", "Facilitator key.pdf", "Facilitation.txt"]
    for name, expected in [("WCC-participants.zip", parts), ("WCC-practitioner-review.zip", full)]:
        with ZipFile(dest / name) as archive:
            require(archive.namelist() == expected and archive.testzip() is None, name)
            for item in expected:
                content = archive.read(item)
                require(content == (dest / item).read_bytes(), item)
                require(not any(v in content for v in (b"/Users/", b"file://", b"Synthetic test only")), item)
        print(name, len(expected), "files checked", sha256((dest / name).read_bytes()).hexdigest())
    check_pdf(dest / parts[1], data, False)
    check_pdf(dest / "Facilitator key.pdf", data, True)


if __name__ == "__main__":
    main()
