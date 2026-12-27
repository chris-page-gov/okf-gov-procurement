"""Build a self-contained practitioner walkthrough from the casebook and frozen Gold set."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/evaluation"
BOOK = BASE / "workshop"
PIN = "a610fe2dd24a15e75720ddbc75924d87906dd331"
GOLD_HASH = "db4b4b6b6c3f4f0d0d28e11e3af926a7e38cded3ba3a7c489aac06b608c2f5d4"
GROUPS = [
    ("payments", "Finance & transparency", 3),
    ("notices", "Procurement & search", 2),
    ("models", "Architecture & data", 2),
    ("reuse", "Reuse & licensing", 3),
]


def sections(name):
    parts = (BOOK / name).read_text(encoding="utf-8").split("\n## ")
    return [p.strip().split("\n\n") for p in parts[1:] if p.startswith("GQ-")]


def build():
    gold = (BASE / "gold-questions.json").read_bytes()
    if sha256(gold).hexdigest() != GOLD_HASH:
        raise ValueError("Gold set changed. Reconcile answers, evidence and revision before rebuilding.")
    questions = {q["id"]: q for q in json.loads(gold)["gold_questions"]}
    key = {q: (conclusion, challenge) for q, conclusion, challenge in sections("facilitator.md")}
    cases = sections("cases.md")
    data = {"repo": "chris-page-gov/okf-gov-procurement", "branch": PIN, "title": "WCC procurement review",
            "goldSha256": GOLD_HASH, "layers": [], "nodes": [], "edges": [], "walkthrough": []}
    marker = 0
    for lane, (group, name, size) in enumerate(GROUPS):
        data["layers"].append({"id": group, "name": name, "color": "#16665d", "accent": "#a6e6d8", "bg": "#123852"})
        for col in range(size):
            heading, lead, table, task, links = cases[marker]
            qid, title = heading.split(" / ")
            role, story = lead.split(" · ")
            q = questions[qid]
            conclusion, challenge = key[qid]
            rows = [[s.strip() for s in line.strip("|").split("|")] for line in table.splitlines()[2:]]
            refs = re.findall(r"\[([^]]+)\]\((https://[^)\s]+)\)", links)
            if len(rows) != 3 or any(len(row) != 3 for row in rows) or len(refs) < 2 or len(refs) != links.count("]("):
                raise ValueError("Check case evidence and sources for " + qid)
            marker += 1
            node = {"id": qid, "label": title, "sub": qid, "layer": group, "x": 205 + col * 276, "y": 26 + 124 * lane,
                    "w": 248, "h": 58, "path": "docs/evaluation/workshop/cases.md", "role": role, "snippet": story}
            data["nodes"].append(node)
            edge_ids = []
            if col:
                previous = data["nodes"][-2]["id"]
                edge_ids.append(previous + ">" + qid)
                data["edges"].append({"id": edge_ids[0], "from": previous, "to": qid, "label": "Next case"})
            data["walkthrough"].append({"step": marker, "focusNode": qid, "title": title, "activeNodes": [qid],
                "activeEdges": edge_ids, "summary": story, "narration": task, "rows": rows, "refs": refs, "caseAnswer": conclusion,
                "challenge": challenge, "gold": q, "line": gold.decode().split('"id": "' + qid + '"')[0].count("\n")+1})
    if (marker != len(cases) or marker != len(questions) or len(questions) != 10 or
            {n["id"] for n in data["nodes"]} != set(questions) or set(key) != set(questions)):
        raise ValueError("Require one exercise and review note for each of the ten questions")
    data["version"] = sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:12]
    return data


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Local output directory")
    parser.add_argument("--map", action="store_true", help="Also export input for Google Repo Walkthrough validation")
    opts = parser.parse_args()
    write_pages(opts.out, opts.map)


def script_data(data):
    return "window.WALKTHROUGH_DATA = " + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + ";\n"


def template(name, inserts):
    text = (BOOK / name).read_text(encoding="utf-8")
    for key, value in inserts.items():
        if text.count(key) != 1:
            raise ValueError(f"Expected exactly one {key} in {name}")
        text = text.replace(key, value)
    return text


def viewer(js, form_url=None):
    # Only the offline workshop accepts, restores or exports written answers.
    if form_url:
        journey = template("forms.js", {"/* FORM_URL */": json.dumps(form_url)})
        actions = '<button id="privacy">Privacy</button>'
        notice = '<p>WCC colleagues give feedback once in Microsoft Forms. This page collects no answers.</p>'
        file_input = status = ""
        styles = (BOOK / "forms.css").read_text(encoding="utf-8")
    else:
        journey = "\n".join((BOOK / f).read_text(encoding="utf-8") for f in ("review.js", "offline.js"))
        actions = '<button id="results">My review</button><button class="strong" id="save">Save review</button>'
        notice = ('<p>Responses stay in this tab until you save a file. Use public information only. '
                  'Save before closing or refreshing.</p>')
        file_input = '<input type="file" accept=".json,application/json" id="load" hidden>'
        status = '<div id="saveNotice" role="status"></div>'
        styles = (BOOK / "offline.css").read_text(encoding="utf-8")
    return template("viewer.tmpl", {
        "<!-- ACTIONS -->": actions, "<!-- NOTICE -->": notice, "<!-- IMPORT -->": file_input,
        "<!-- STATUS -->": status, "/* CUSTOM STYLE */": styles, "/* JOURNEY */": journey, "/* DATA */": js,
    })


def write_pages(out, export_map=False):
    data = build()
    js = script_data(data)
    out.mkdir(parents=True, exist_ok=True)
    (out / "Start here.html").write_text(viewer(js), encoding="utf-8")
    comparison = template("compare.tmpl", {
        "/* REVIEW */": (BOOK / "review.js").read_text(encoding="utf-8"), "/* DATA */": js,
    })
    (out / "Compare reviews.html").write_text(comparison, encoding="utf-8")
    for source, name in [("participant.txt", "Read me.txt"), ("facilitation.txt", "Facilitation.txt")]:
        (out / name).write_bytes((BOOK / source).read_bytes())
    if export_map:
        (out / "data.js").write_text(js, encoding="utf-8")
    print("Built 10 cases with Gold answers at", PIN, "workshop", data["version"])


if __name__ == "__main__":
    main()
