#!/usr/bin/env python3
"""Audit three pinned FTS classification paths without executing PHP or SQL."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "source/lgts/2bada8b"
FILES = ("fetch_contracts.php", "import_fts.php", "refresh_fts.php")
SCHEMA = "schema.sql"
OUTPUT = ROOT / "bundle/fork-classifier-audit.json"
REVISION = "2bada8b63e5f4abaf8610e3544000bf19118ae0c"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pinned_bytes(name: str, manifest: dict) -> bytes:
    relative = f"source/lgts/2bada8b/{name}"
    group = next(row for row in manifest["groups"] if row["id"] == "lgts-fork-2bada8b")
    matches = [row for row in group["files"] if row["path"] == relative]
    if len(matches) != 1:
        raise ValueError(f"missing pinned source: {relative}")
    content = (ROOT / relative).read_bytes()
    if len(content) != matches[0]["bytes"] or sha256(content) != matches[0]["sha256"]:
        raise ValueError(f"source hash differs: {relative}")
    return content


def extract_rules(name: str, source: str) -> dict:
    cpv = re.search(
        r"(?:define\(\s*['\"]TECH_CPVS['\"]\s*,|const\s+TECH_CPVS(?:_R)?\s*=)\s*\[([^]]+)\]",
        source,
    )
    block = re.search(r"const\s+LGAM_RULES(?:_R)?\s*=\s*\[(.*?)\n\];", source, re.S)
    if not cpv or not block:
        raise ValueError(f"unrecognised rule-table syntax: {name}")
    cpv_codes = re.findall(r"'([^']+)'", cpv.group(1))
    if re.sub(r"'[^']+'|[\s,]", "", cpv.group(1)):
        raise ValueError(f"unexpected CPV literal syntax: {name}")
    keys = re.findall(r"^\s*\[\s*'([^']+)'\s*,\s*'([^']+)'\s*,", block.group(1), re.M)
    if len(keys) != len(set(keys)) or not keys or len(cpv_codes) != len(set(cpv_codes)):
        raise ValueError(f"duplicate or empty classifier identities: {name}")
    # These are static rule identifiers, not an accepted CPV-to-LGAM crosswalk.
    return {
        "source_url": f"https://github.com/chris-page-gov/lg-transparency-spend/blob/{REVISION}/contracts/{name}",
        "cpv_divisions_used_as_gate": cpv_codes,
        "rule_key_count": len(keys),
        "rule_keys": sorted("/".join(key) for key in keys),
        "rule_block_sha256": sha256(block.group(1).encode("utf-8")),
    }


def schema_observations(source: str) -> dict:
    tables = {}
    for table in ("ct_transparency_spend", "ct_contracts", "ct_service_keywords"):
        match = re.search(rf"CREATE TABLE `{table}` \((.*?)\n\) ENGINE=", source, re.S)
        if not match:
            raise ValueError(f"schema table missing: {table}")
        tables[table] = match.group(1)
    expected = {
        "spend_category": ("ct_transparency_spend", r"`category` varchar\(200\) DEFAULT NULL"),
        "spend_validation_status": ("ct_transparency_spend", r"`validation_status` enum\('valid','invalid','uncertain'\)"),
        "contract_cpv_division": ("ct_contracts", r"`cpv_division` varchar\(5\) DEFAULT NULL"),
        "service_keyword_ruling": ("ct_service_keywords", r"`ruling` enum\('valid','invalid'\)"),
    }
    for label, (table, pattern) in expected.items():
        if not re.search(pattern, tables[table]):
            raise ValueError(f"schema field changed: {label}")
    return {
        "spend_category": "varchar(200) nullable: source category field, not a defined project code list",
        "spend_validation_status": ["valid", "invalid", "uncertain"],
        "contract_cpv_division": "varchar(5) nullable: stored on notice/contract records",
        "service_keyword_ruling": ["valid", "invalid"],
        "source_url": f"https://github.com/chris-page-gov/lg-transparency-spend/blob/{REVISION}/db/schema.sql",
    }


def report() -> dict:
    manifest = json.loads((ROOT / "source/manifest.json").read_text(encoding="utf-8"))
    rules = {name: extract_rules(name, pinned_bytes(name, manifest).decode("utf-8")) for name in FILES}
    cpv_sets = {tuple(row["cpv_divisions_used_as_gate"]) for row in rules.values()}
    if len(cpv_sets) != 1:
        raise ValueError("the three CPV gate lists differ; inspect before interpreting the audit")
    key_sets = {name: set(row["rule_keys"]) for name, row in rules.items()}
    base = key_sets[FILES[0]]
    comparisons = {
        name: {
            "missing_from_fetch_rules": sorted(base - key_sets[name]),
            "additional_to_fetch_rules": sorted(key_sets[name] - base),
            "shared_keys": len(base & key_sets[name]),
        }
        for name in FILES[1:]
    }
    return {
        "schema": "okf-gov-procurement-fork-classifier-audit.v1",
        "status": "static-review-candidate",
        "fork_commit": REVISION,
        "source_manifest_sha256": sha256((ROOT / "source/manifest.json").read_bytes()),
        "classification_paths": rules,
        "comparisons": comparisons,
        "all_rule_key_sets_identical": len({frozenset(keys) for keys in key_sets.values()}) == 1,
        "schema_observations": schema_observations(pinned_bytes(SCHEMA, manifest).decode("utf-8")),
        "limits": [
            "Static source review only: PHP and SQL are not executed.",
            "Different rule sets do not alone prove a particular notice will be classified differently.",
            "The CPV divisions are gates in local regex classifiers, not accepted CPV-to-LGAM equivalence mappings.",
            "No WCC transaction or notice population was inspected.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    value = report()
    content = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    if args.write:
        OUTPUT.write_bytes(content)
    elif not OUTPUT.is_file() or OUTPUT.read_bytes() != content:
        raise SystemExit("fork classifier audit differs; run --write")
    print(json.dumps({"status": "passed", "mode": "write" if args.write else "check",
                      "rule_counts": {name: row["rule_key_count"] for name, row in value["classification_paths"].items()},
                      "all_rule_key_sets_identical": value["all_rule_key_sets_identical"]}, sort_keys=True))


if __name__ == "__main__":
    main()
