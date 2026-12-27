#!/usr/bin/env python3
"""Render human-readable research tables from the checked JSON evidence."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs/research"


def read(name: str) -> dict:
    return json.loads((RESEARCH / name).read_text(encoding="utf-8"))


def cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(headers: list[str], rows: list[list[object]]) -> str:
    output = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    output.extend("| " + " | ".join(cell(x) for x in row) + " |" for row in rows)
    return "\n".join(output) + "\n"


def register_md(register: dict) -> str:
    counts = register["reconciliation"]
    rows = [[f"`{r['id']}`", r["name"], r["record_kind"], r["version"],
             f"[Publisher]({r['source_url']})", f"{r['term_import_status']} / {r['rights_category']}"]
            for r in register["records"]]
    return (
        "# Candidate procurement vocabulary register\n\n"
        "**As at:** 27 December 2026\n\n"
        "**Machine register:** [vocabulary-register.json](vocabulary-register.json)\n\n"
        "This inventory distinguishes controlled vocabularies from fields, portals, legal schedules, "
        "data standards, ontologies and source documents. It covers **"
        f"{counts['candidate_records']} dated candidate records**, including every one of the "
        "[75 assets in the observed EU eProcurement tables index](eu-eprocurement-catalogue.md). "
        "This is a defined research boundary, not a census of all UK or international vocabularies "
        "or a claim that WCC uses every entry.\n\n"
        "A record in the [graph](../../bundle/index.md) does not mean its terms are in the graph. "
        "The import states are " + ", ".join(f"{n} `{k}`" for k, n in counts["term_import_status_counts"].items()) +
        ". Rights categories are research dispositions, not legal certification. Read the "
        "[source-specific rights review](rights-review.md) before reusing any component.\n\n"
        "The EU asset catalogue records displayed version and licence metadata for each page. "
        "A blank licence field leaves term redistribution unresolved. A shared eForms identifier "
        "is recorded as a qualified catalogue relationship, never as term equivalence.\n\n"
        "## Inventory\n\n" + table(["ID", "Asset or source", "Kind", "Version", "Source", "Terms / rights"], rows) +
        "\nFull reasons, next checks and EU dataset URIs are in the machine register. "
        "The [crosswalk coverage matrix](crosswalk-coverage.md) records a disposition for every ID.\n"
    )


def crosswalk_md(crosswalk: dict, catalogue: dict, sdk: dict) -> str:
    assets = catalogue["assets"]
    matches = [a for a in assets if a["dataset_uri"].rsplit("/", 1)[-1] in sdk]
    aligned = [a for a in matches if a["version"] == sdk[a["dataset_uri"].rsplit("/", 1)[-1]]["version"]]
    rows = [[f"`{a['id']}`", f"`{a['source_ref']}` → `{a['target_ref']}`", a["relation"],
             a["status"], f"[Source]({a['evidence_urls'][0]})"] for a in crosswalk["assertions"]]
    return (
        "# Candidate procurement crosswalk\n\n"
        "**As at:** 27 December 2026\n\n"
        "**Machine assertions:** [crosswalk.json](crosswalk.json)\n\n"
        f"There are **{len(crosswalk['assertions'])} qualified assertions**. The EU asset index and pinned "
        f"eForms SDK share {len(matches)} list identifiers; {len(aligned)} displayed versions match and "
        f"{len(matches)-len(aligned)} differ. The pre-existing CPV–SDK assertion covers one of the "
        "matching identifiers. A shared identifier or version is catalogue evidence only: "
        "it does not establish identical terms, a UK field mapping or a licence to copy either list.\n\n"
        "Every relationship is reified with direction, source and target versions, evidence, "
        "scope and review action. None is serialised as `skos:exactMatch`, `skos:closeMatch` or "
        "`owl:sameAs`. The single local Booking `closeMatch` remains a review candidate. "
        "WCC account and cost codes have an explicit **no mapping to CPV** control. "
        "The dated FTS CPV field assertion does not prove the current schema or CPVS support.\n\n"
        "## Assertions\n\n" + table(["ID", "From → to", "Relation", "Status", "Evidence"], rows) +
        "\nRead each machine assertion's rationale, field scope and required reviewer before use. "
        "The [coverage matrix](crosswalk-coverage.md) also names records with no assertion.\n"
    )


def coverage_md(coverage: dict) -> str:
    rows = []
    for r in coverage["records"]:
        links = ", ".join(f"`{ident}`" for ident in r["assertion_ids"]) or "None"
        rows.append([f"`{r['id']}`", r["record_kind"], r["term_import_status"] + " / " + r["rights_category"],
                     r["coverage_status"], links, r["next_reviewer"]])
    return (
        "# Crosswalk coverage matrix\n\n"
        f"As at 27 December 2026, this matrix accounts for all **{coverage['record_count']}** "
        f"records in the [register](vocabulary-register.md) against **{coverage['assertion_count']}** "
        "[qualified assertions](crosswalk.md). It is accounting for this dated inventory, "
        "not proof of worldwide vocabulary completeness or accepted equivalence. "
        "A listed assertion may be a candidate, a scheme reference or an explicit no-mapping control.\n\n"
        "The [machine matrix](crosswalk-coverage.json) retains each source URL, unmapped reason, "
        "next review action and assertion status. Rights gaps remain open even where a "
        "catalogue relationship exists.\n\n" +
        table(["Register ID", "Kind", "Terms / rights", "Coverage", "Assertions", "Next reviewer"], rows)
    )


def eu_md(catalogue: dict, sdk: dict) -> str:
    rows = []
    for a in catalogue["assets"]:
        slug = a["dataset_uri"].rsplit("/", 1)[-1]
        sdk_version = sdk[slug]["version"] if slug in sdk else "Not listed"
        comparison = "Same version" if slug in sdk and sdk_version == a["version"] else ("Different version" if slug in sdk else "No matching SDK ID")
        rows.append([f"[{a['name']}]({a['asset_url']})", f"`{slug}`", a["dataset_type"], a["version"],
                     a["asset_licence_display"] or "Not displayed", sdk_version, comparison])
    return (
        "# EU eProcurement table catalogue\n\n"
        "**Observed:** 27 December 2026\n\n"
        "**Machine capture:** [eu-eprocurement-catalogue.json](eu-eprocurement-catalogue.json)\n\n"
        "The [official eProcurement index](https://op.europa.eu/en/web/eu-vocabularies/e-procurement/tables) "
        "listed **75 dataset assets**. We captured their public page metadata, versions and "
        "page digests, without copying their term lists. Seven pages displayed a licence field; "
        "the other 68 did not. A displayed licence still needs checking against the exact "
        "component, language and intended derived use. Page digests bind the observed HTML, "
        "which may contain changing site markup; they are not hashes of the term releases. "
        "The [Publications Office copyright notice]"
        "(https://op.europa.eu/en/web/about-us/legal-notices/publications-office-of-the-european-union-copyright) "
        "specifically directs CELLAR and EU Vocabularies reuse questions to its rights team.\n\n"
        "The SDK column compares the asset's URI suffix with list IDs in the pinned "
        "[eForms SDK 1.16.1 catalogue](../../source/eforms/1.16.1/codelists.json). "
        "Matching IDs do not prove identical terms. Some releases have moved since that SDK.\n\n" +
        table(["Official asset", "URI suffix", "Type", "Displayed version", "Displayed licence", "SDK version", "Comparison"], rows)
    )


def glossary_md(glossary: dict, register: dict) -> str:
    names = {r["id"]: r["name"] for r in register["records"]}
    rows = [[f"`{r['id']}`", r["term"], r["definition"],
             ", ".join(names[x] for x in r["source_refs"]) or "Original working distinction"]
            for r in glossary["entries"]]
    return (
        "# Working procurement and technology glossary\n\n"
        "These **original working definitions** help reviewers distinguish what a field, "
        "classification or graph edge can and cannot say. They are not official meanings "
        "assigned by a source publisher. Source references give context, not a claim that "
        "the wording was copied or approved. The [machine glossary](glossary.json) and "
        "[graph](../../bundle/index.md) carry the same concepts.\n\n" +
        table(["ID", "Term", "Working definition", "Context"], rows) +
        "\nA practitioner review should test each definition against concrete records, "
        "especially supplier roles, technology-spend boundaries and the distinctions "
        "between CPV, ProClass, SeRCOP, finance codes and LGAM capabilities.\n"
    )


def main(write_outputs: bool) -> None:
    register = read("vocabulary-register.json")
    crosswalk = read("crosswalk.json")
    coverage = read("crosswalk-coverage.json")
    catalogue = read("eu-eprocurement-catalogue.json")
    glossary = read("glossary.json")
    sdk_rows = json.loads((ROOT / "source/eforms/1.16.1/codelists.json").read_text(encoding="utf-8"))["codelists"]
    sdk = {r["id"]: r for r in sdk_rows}
    outputs = {
        "vocabulary-register.md": register_md(register),
        "crosswalk.md": crosswalk_md(crosswalk, catalogue, sdk),
        "crosswalk-coverage.md": coverage_md(coverage),
        "eu-eprocurement-catalogue.md": eu_md(catalogue, sdk),
        "glossary.md": glossary_md(glossary, register),
    }
    for name, content in outputs.items():
        path = RESEARCH / name
        if write_outputs:
            path.write_text(content, encoding="utf-8")
        elif not path.is_file() or path.read_text(encoding="utf-8") != content:
            raise ValueError(f"research document differs: {name}")
    print(f"checked {len(outputs)} research documents")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    main(args.write)
