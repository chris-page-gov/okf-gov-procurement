"""Verify the public case observations from supplied local files, without a network call."""

import argparse
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

from lxml import etree as ET
from audit_fork_classifiers import FILES, pinned_bytes

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs/evaluation/workshop"
NOTICE_HASHES = {
    "010168-2025": "bbd8483076ba31344f49f7587e9cd7320854ba04128c9feabb7645f3d8cd4562",
    "020920-2025": "2fa0899698ae77bbbcd27eed29dd1eb8cb5d8d61fc0422fa41f07d3374d62131",
}
WORKBOOK = "9425f5f2617d6a6ca0bef89228c2875f422e053a5ad1d1db77a5c1c844bb9560"
PIPELINE = "de02fb80793b49d80a55ff348b904b8f0ad24aa431a82e8ae66221dc218126c0"


def check(test, message):
    if not test:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def payments(path):
    check(digest(path.read_bytes()) == WORKBOOK, "WCC workbook bytes changed")
    with ZipFile(path) as z:
        def xml(name):
            return ET.fromstring(z.read("xl/" + name + ".xml"), ET.XMLParser(resolve_entities=False, no_network=True))
        check(xml("workbook").findall(".//{*}sheet")[1].get("name") == "pound_500", "Wrong sheet")
        strings = ["".join(i.itertext()) for i in xml("sharedStrings")]
        rows = {}
        for row in xml("worksheets/sheet2").iterfind(".//{*}row"):
            cols = {}
            for cell in row.findall("{*}c"):
                value = cell.findtext("{*}v")
                if value is not None:
                    cols[re.sub("[0-9]", "", cell.get("r"))] = strings[int(value)] if cell.get("t") == "s" else value
            rows[int(row.get("r"))] = cols
    check([rows[4][k] for k in "BCDEFG"] == ["Supplier Name", "Trans No", "Account", "Description", "Amount", "Pay date"], "Headers changed")
    for index, supplier, account, description, amount, day in [
        (2247, "Civica UK Ltd", "R4506", "IT Support & Maintenance", "632.50", 1),
        (12751, "Xma Ltd", "R4505", "ICT Supplies / Consumables", "749.44", 22),
    ]:
        r = rows[index]
        check((r["B"], r["D"], r["E"], Decimal(r["F"]), date(1899, 12, 30) + timedelta(days=int(r["G"]))) ==
              (supplier, account, description, Decimal(amount), date(2025, 12, day)), f"Inspect row {index}")
    check(rows[2247]["C"] == "52251081" and rows[2247]["H"] == "Corporate Services", "Payment locator changed")
    subset = [r for n, r in rows.items() if n > 4 and r.get("D") == "R4506"]
    check(all(r["E"] == "IT Support & Maintenance" and 45992 <= int(r["G"]) <= 46022 for r in subset), "Period or category changed")
    amounts = [Decimal(r["F"]).quantize(Decimal(".01")) for r in subset]
    positives, negatives = ([x for x in amounts if x > 0], [x for x in amounts if x < 0])
    check((len(amounts), len(positives), len(negatives), sum(positives), sum(negatives), sum(amounts)) ==
          (21, 20, 1, Decimal("404166.07"), Decimal("-4063.00"), Decimal("400103.07")), "Payment totals changed")
    return {"workbook_sha256": WORKBOOK, "sheet": "pound_500", "account": "R4506", "positive": len(positives),
            "negative": len(negatives), "net_gbp_ex_vat": str(sum(amounts)), "checked_rows": [2247, 12751]}


def release(path, ref):
    packet = json.loads(path.read_bytes())
    rows = [r for r in packet["releases"] if r["id"] == ref]
    check(len(rows) == 1 and packet["license"].endswith("/open-government-licence/version/3/"), "Inspect release or licence")
    row = rows[0]
    data = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    check(digest(data) == NOTICE_HASHES[ref] and row["buyer"]["name"] == "Warwickshire County Council", f"Release changed {ref}")
    return row


def booking_test(title):
    """Read the three narrow Booking patterns as text. Never run the importers."""
    manifest = json.loads((ROOT / "source/manifest.json").read_text())
    permitted = {r"booking[\s-]system", r"appointment[\s-]system", r"diary[\s-]manag"}
    results = {}
    for name in FILES:
        code = pinned_bytes(name, manifest).decode()
        lines = [line.strip() for line in code.splitlines() if line.strip().startswith("['capabilities','booking'")]
        check(len(lines) == 1 and lines[0].endswith("false],"), f"Inspect Booking rule in {name}")
        expressions = re.findall(r"'/([^']+)/i'", lines[0])
        check(set(expressions) <= permitted and len(expressions) == lines[0].count("/i'"), f"Pattern change in {name}")
        def hits(text):
            return any(re.search(p, text, flags=re.I | re.ASCII) for p in expressions)
        results[name] = {"title": hits(title), "synthetic_diary_management": hits("diary management")}
        check(hits(title) and hits("diary management") == (name != "refresh_fts.php"), f"Booking result changed in {name}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="External directory with the four public files named in the workshop guide")
    base = parser.parse_args().inputs.resolve()
    stats = payments(base / "WCCC-428063900-2203.xlsx")
    pdf = base / "WCCC-910441259-844.pdf"
    check(digest(pdf.read_bytes()) == PIPELINE, "Pipeline bytes changed")
    page = subprocess.check_output(["pdftotext", "-f", "1", "-l", "1", "-layout", str(pdf), "-"], timeout=10).decode()
    check(re.search(r"1261\.1\s+Budget Planning Software for Schools\s+01/09/2026\s+31/08/2029\s+£159,000", page), "Inspect pipeline row")
    schools, booking = [release(base / (ref + ".json"), ref) for ref in NOTICE_HASHES]
    a, b = schools["tender"], booking["tender"]
    check(a["id"] == "WCC - 21303" and a["classification"]["id"] == "72000000" and
          schools["awards"][0]["status"] == "unsuccessful" and "maximum spend of £550,000.00" in
          a["lots"][0]["options"]["description"], "Inspect schools outcome")
    check("classification" not in b and b["id"] == "WCC - 22528" and b["status"] == "planning" and
          [c["id"] for c in b["items"][0]["additionalClassifications"] if c["scheme"] == "CPV"] ==
          ["48000000", "72222300", "72260000"], "Inspect booking classification")
    def matches(t, include_items):
        fields = [t.get("classification", {})]
        if include_items:
            fields += [c for item in t.get("items", []) for c in item.get("additionalClassifications", [])]
        return any(c.get("scheme") == "CPV" and c.get("id") == "48000000" for c in fields)
    results = [[r["id"] for r in (schools, booking) if matches(r["tender"], mode)] for mode in (False, True)]
    check(results == [[], ["020920-2025"]], "Search changed")
    report = {"payments": stats, "pipeline_sha256": PIPELINE, "release_sha256": NOTICE_HASHES,
              "tender_only": results[0], "including_items": results[1], "booking_pattern_only": booking_test(b["title"])}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
