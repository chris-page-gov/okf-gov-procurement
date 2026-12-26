#!/usr/bin/env python3
"""Check the bounded public-source snapshot without fetching or executing it."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
MANIFEST = SOURCE / "manifest.json"
GROUP_ROOTS = {
    "ocds-1.1.5": "source/ocds/1.1.5/",
    "eforms-sdk-1.16.1-metadata": "source/eforms/1.16.1/",
    "epo-5.2.0": "source/epo/5.2.0/",
    "gds-lgam-2026-12-26": "source/gds-local/lgam/2026-12-26/",
    "lgts-fork-2bada8b": "source/lgts/2bada8b/",
}


def fail(message: str) -> None:
    raise SystemExit(f"source snapshot invalid: {message}")


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("schema") != "okf-gov-procurement-source-manifest.v1":
        fail("unrecognised manifest schema")
    seen: set[str] = set()
    ids: set[str] = set()
    counts: dict[str, int] = {}
    for group in manifest["groups"]:
        ident = group["id"]
        if ident in ids or ident not in GROUP_ROOTS:
            fail(f"duplicate source family {ident}")
        ids.add(ident)
        if not group["source_url"].startswith("https://"):
            fail(f"source family {ident} lacks an HTTPS source")
        if not group["rights_evidence_url"].startswith("https://"):
            fail(f"source family {ident} lacks rights evidence")
        if not group["rights_summary"]:
            fail(f"source family {ident} lacks a rights decision")
        counts[ident] = len(group["files"])
        for item in group["files"]:
            relative = Path(item["path"])
            if relative.is_absolute() or ".." in relative.parts or relative.parts[0] != "source":
                fail(f"unsafe path {relative}")
            if not relative.as_posix().startswith(GROUP_ROOTS[ident]):
                fail(f"asset outside declared family {relative}")
            path = ROOT / relative
            if item["path"] in seen or not path.is_file() or path.is_symlink():
                fail(f"duplicate, missing or linked asset {relative}")
            seen.add(item["path"])
            content = path.read_bytes()
            if len(content) != item["bytes"] or hashlib.sha256(content).hexdigest() != item["sha256"]:
                fail(f"digest or byte count changed for {relative}")

    actual = {p.relative_to(ROOT).as_posix() for p in SOURCE.rglob("*")
              if p.is_file() and p.name != ".DS_Store"}
    expected = seen | {"source/manifest.json", "source/README.md"}
    if actual != expected:
        fail(f"file-set mismatch: extra={sorted(actual - expected)}, missing={sorted(expected - actual)}")
    if ids != set(GROUP_ROOTS):
        fail(f"source-family mismatch: {sorted(ids ^ set(GROUP_ROOTS))}")
    if counts.get("ocds-1.1.5") != 18:
        fail("OCDS 1.1.5 snapshot must contain 18 licensed CSV files")
    excluded = manifest.get("excluded_components", [])
    if len(excluded) != 1 or excluded[0].get("id") != "ocds-currency-iso-4217":
        fail("ISO 4217 collection exclusion metadata is missing")
    if excluded[0].get("observed_rows") != 302 or excluded[0].get("publication") != "metadata-only":
        fail("ISO 4217 exclusion denominator or rights boundary changed")
    if (SOURCE / "ocds/1.1.5/codelists/currency.csv").exists():
        fail("ISO 4217 currency collection must remain excluded")
    if counts.get("eforms-sdk-1.16.1-metadata") != 2:
        fail("eForms snapshot must remain metadata and licence only")
    if counts.get("gds-lgam-2026-12-26") != 1:
        fail("LGAM snapshot must contain one dated HTML page")
    if counts.get("lgts-fork-2bada8b") != 3:
        fail("fork snapshot must contain only the reviewed two source files and licence")

    ocds_rows = 0
    for path in (SOURCE / "ocds/1.1.5/codelists").glob("*.csv"):
        rows = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
        if not rows or any(not row.get("Code") for row in rows):
            fail(f"empty or uncoded OCDS list {path.name}")
        ocds_rows += len(rows)
    if ocds_rows != 140:
        fail(f"admitted OCDS row denominator changed: {ocds_rows} versus 140")
    eforms = json.loads((SOURCE / "eforms/1.16.1/codelists.json").read_text(encoding="utf-8"))
    if eforms.get("sdkVersion") != "1.16.1" or len(eforms.get("codelists", [])) != 273:
        fail("eForms metadata version or 273-list denominator changed")
    if len({row["id"] for row in eforms["codelists"]}) != 273:
        fail("eForms list identifiers are not unique")
    epo_files = list((SOURCE / "epo/5.2.0/implementation").rglob("*.ttl"))
    if len(epo_files) != 42:
        fail("ePO 5.2.0 should contain 42 Turtle modules, restrictions and shapes")
    if list((SOURCE / "eforms").rglob("*.gc")):
        fail("eForms term lists have not passed component rights review")
    print(json.dumps({"status": "passed", "source_families": len(ids),
                      "files": len(seen), "ocds_codelists": 19,
                      "ocds_admitted_rows": ocds_rows, "ocds_excluded_currency_rows": 302,
                      "eforms_catalogue_entries": 273, "epo_turtle_files": 42},
                     sort_keys=True))


if __name__ == "__main__":
    main()
