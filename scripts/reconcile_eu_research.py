#!/usr/bin/env python3
"""Reconcile the dated EU catalogue with the candidate register and crosswalk.

This only adds catalogue metadata and identifier-level SDK relationships. It
never imports source terms or asserts semantic equivalence.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs/research"
EXISTING_IDS = {
    "cpv": "cpv-main-2008",
    "cpvsuppl": "cpv-supplement-2008",
    "cofog": "cofog-1999",
    "buyer-legal-type": "eu-nal-buyer-legal-type",
    "procurement-procedure-type": "eu-nal-procedure-type",
    "notice-type": "eu-nal-notice-type",
    "award-criterion-type": "eu-nal-award-criterion-type",
    "legal-basis": "eu-nal-legal-basis",
    "main-activity": "eu-nal-main-activity",
}
SDK_SOURCE = "https://github.com/OP-TED/eForms-SDK/blob/1ee66d305497d8848b7dd66d205e19e9bb1db958/codelists/codelists.json"


def read(name: str) -> dict:
    return json.loads((RESEARCH / name).read_text(encoding="utf-8"))


def write(name: str, data: dict) -> None:
    (RESEARCH / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def asset_rights(asset: dict) -> str:
    shown = asset["asset_licence_display"]
    if shown:
        return f"Official asset page displays {shown}; component term source and redistribution conditions still require review."
    return "No asset licence displayed in the dated EU Vocabularies page; full term and mapping redistribution remains unresolved."


def add_register(register: dict, assets: list[dict]) -> None:
    by_id = {row["id"]: row for row in register["records"]}
    for asset in assets:
        slug = asset["dataset_uri"].rsplit("/", 1)[-1]
        ident = EXISTING_IDS.get(slug, "eu-nal-" + slug)
        if ident not in by_id:
            row = {
                "id": ident,
                "name": "EU eProcurement: " + asset["name"],
                "version": asset["version"],
                "source_url": asset["asset_url"],
                "applicability": "reference-only",
                "rights_status": asset_rights(asset),
                "term_import_status": "none",
                "reason": "Listed in the official EU eProcurement tables catalogue; this is an EU reference, not evidence of UK or WCC adoption.",
                "next_check": "Confirm the asset release, component rights and UK relevance before importing terms or proposing semantic mappings.",
                "record_kind": "controlled-vocabulary",
                "rights_category": "unresolved",
            }
            by_id[ident] = row
            register["records"].append(row)
        row = by_id[ident]
        row["eu_dataset_uri"] = asset["dataset_uri"]
        row["eu_catalogue_asset_url"] = asset["asset_url"]
        row["eu_asset_version"] = asset["version"]
        row["eu_dataset_type"] = asset["dataset_type"]
        row["eu_asset_licence_display"] = asset["asset_licence_display"]
        row["eu_asset_page_sha256"] = asset["asset_html_sha256"]
        if ident.startswith("eu-nal-"):
            row["source_url"] = asset["asset_url"]
            row["version"] = asset["version"]
            row["rights_status"] = asset_rights(asset)
            row["next_check"] = "Check the asset's own release and component reuse conditions; compare its identifier and version with the pinned eForms SDK before any term mapping."
        if ident in {"cpv-main-2008", "cpv-supplement-2008"}:
            row["rights_status"] = asset_rights(asset)
            row["next_check"] = "Clarify CELLAR/EU Vocabularies reuse for the 2008 code, label and hierarchy asset before public term import."
    kind_counts = Counter(row["record_kind"] for row in register["records"])
    rights_counts = Counter(row["rights_category"] for row in register["records"])
    status_counts = Counter(row["term_import_status"] for row in register["records"])
    app_counts = Counter(row["applicability"] for row in register["records"])
    reconciliation = register["reconciliation"]
    reconciliation["candidate_records"] = len(register["records"])
    reconciliation["unique_ids"] = len(by_id)
    reconciliation["term_import_status_counts"] = dict(status_counts)
    reconciliation["applicability_counts"] = dict(app_counts)
    reconciliation["rights_not_cleared_records"] = sum(row["rights_category"] != "cleared-with-attribution" for row in register["records"])
    reconciliation["record_kind_counts"] = dict(kind_counts)
    reconciliation["rights_category_counts"] = dict(rights_counts)
    reconciliation["coverage_claim"] = "Dated candidate inventory including all 75 links in the official EU eProcurement tables index; not an exhaustive international or UK vocabulary census."
    reconciliation["eu_eprocurement_index_assets"] = len(assets)


def add_crosswalk(crosswalk: dict, assets: list[dict], sdk: dict) -> None:
    existing = {row["id"] for row in crosswalk["assertions"]}
    for asset in assets:
        slug = asset["dataset_uri"].rsplit("/", 1)[-1]
        if slug not in sdk or slug == "cpv":
            continue  # CPV already has a specific pinned SDK assertion.
        ident = "CW-EU-EFORMS-" + slug.upper()
        if ident in existing:
            continue
        aligned = asset["version"] == sdk[slug]["version"]
        row = {
            "id": ident,
            "source_ref": EXISTING_IDS.get(slug, "eu-nal-" + slug),
            "target_ref": "eu-eforms-sdk-1.16.1#codelist/" + slug,
            "relation": "same-codelist-identifier-in-sdk-catalogue",
            "status": "identifier-and-version-aligned; metadata only" if aligned else "identifier-aligned; displayed versions differ; metadata only",
            "evidence_urls": [asset["asset_url"], SDK_SOURCE],
            "rationale": "The official asset URI suffix and the pinned SDK codelist ID match. " +
                         ("The displayed versions also match." if aligned else "The displayed versions differ, so this is not release identity.") +
                         " No source terms, semantic match or component reuse rights are asserted.",
            "scope": "Official EU eProcurement asset metadata compared with eForms SDK 1.16.1 catalogue metadata only.",
            "review_required": "EU Publications Office and eForms steward to confirm asset lineage, release compatibility, component rights and field use before accepting a term-level mapping.",
            "source_version": asset["version"],
            "target_version": sdk[slug]["version"],
        }
        crosswalk["assertions"].append(row)
    crosswalk["assertions"].sort(key=lambda row: row["id"])
    crosswalk["as_of"] = "2026-12-27"


def add_coverage(coverage: dict, register: dict, crosswalk: dict) -> None:
    old = {row["id"]: row for row in coverage["records"]}
    assertions = crosswalk["assertions"]
    result = []
    for source in register["records"]:
        ident = source["id"]
        row = old.get(ident, {
            "id": ident,
            "coverage_status": "unmapped-no-assertion",
            "coverage_note": "No approved crosswalk; catalogue metadata does not establish UK use or semantic equivalence.",
            "unmapped_reason": "No evidence-backed term or UK field mapping has been reviewed.",
            "next_reviewer": ("OpenPeppol eDelivery list owner and rights reviewer" if ident.startswith("openpeppol-")
                              else "EU Publications Office vocabulary steward and UK procurement specialist"),
            "next_review_action": source["next_check"],
        })
        for key in ("name", "record_kind", "version", "source_url", "applicability", "rights_category", "rights_status", "term_import_status"):
            row[key] = source[key]
        linked = [a for a in assertions if a["source_ref"] == ident or a["target_ref"] == ident or
                  a["source_ref"].startswith(ident + "#") or a["target_ref"].startswith(ident + "#")]
        linked_ids = {a["id"] for a in linked} | set(row.get("assertion_ids", []))
        linked = [a for a in assertions if a["id"] in linked_ids]
        row["assertion_ids"] = [a["id"] for a in linked]
        row["assertions"] = [{"id": a["id"], "relation": a["relation"], "status": a["status"]} for a in linked]
        if linked and row["coverage_status"] == "unmapped-no-assertion":
            row["coverage_status"] = "catalogue-identifier-link-only"
            row["coverage_note"] = "Identifier-level SDK catalogue relationship only; no term-level mapping or rights conclusion."
            row["unmapped_reason"] = ""
        result.append(row)
    coverage["records"] = result
    coverage["as_of"] = "2026-12-27"
    coverage["record_count"] = coverage["unique_record_ids"] = len(result)
    coverage["assertion_count"] = coverage["unique_assertion_ids"] = len(assertions)


def main(write_outputs: bool) -> None:
    catalogue = read("eu-eprocurement-catalogue.json")
    assets = catalogue["assets"]
    if len(assets) != 75:
        raise ValueError("official EU catalogue boundary changed")
    sdk_rows = json.loads((ROOT / "source/eforms/1.16.1/codelists.json").read_text(encoding="utf-8"))["codelists"]
    sdk = {row["id"]: row for row in sdk_rows}
    register = read("vocabulary-register.json")
    crosswalk = read("crosswalk.json")
    coverage = read("crosswalk-coverage.json")
    add_register(register, assets)
    add_crosswalk(crosswalk, assets, sdk)
    add_coverage(coverage, register, crosswalk)
    if write_outputs:
        write("vocabulary-register.json", register)
        write("crosswalk.json", crosswalk)
        write("crosswalk-coverage.json", coverage)
    else:
        current = [read(name) for name in ("vocabulary-register.json", "crosswalk.json", "crosswalk-coverage.json")]
        if current != [register, crosswalk, coverage]:
            raise ValueError("research files do not reconcile with the EU catalogue; run --write")
    print(f"EU catalogue: {len(assets)} assets; register: {len(register['records'])} records; crosswalk: {len(crosswalk['assertions'])} assertions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Update research JSON from the pinned catalogue metadata")
    args = parser.parse_args()
    main(args.write)
