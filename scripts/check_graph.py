#!/usr/bin/env python3
"""Check the generated procurement graph against its pinned source boundaries."""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from rdflib import Dataset, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://chris-page-gov.github.io/okf-gov-procurement/id/"
O = Namespace(BASE + "vocab#")
EXPECTED_MANIFEST_SCHEMA = "okf-gov-procurement-graph-manifest.v1"
EXPECTED_MANIFEST_STATUS = "exploratory-candidate-not-approved-release"
EXPECTED_INPUTS = {
    "source/manifest.json",
    "docs/research/vocabulary-register.json",
    "docs/research/eu-eprocurement-catalogue.json",
    "docs/research/glossary.json",
    "docs/research/crosswalk.json",
    "docs/research/crosswalk-coverage.json",
    "domain-profile/domain-profile.json",
    "scripts/build_graph.py",
    "scripts/source_terms.py",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"graph check failed: {message}")


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def verify_graph_manifest_inputs(manifest: dict, root: Path = ROOT) -> None:
    require(manifest.get("schema") == EXPECTED_MANIFEST_SCHEMA, "unrecognised graph manifest schema")
    require(manifest.get("status") == EXPECTED_MANIFEST_STATUS, "graph manifest status is not the expected exploratory candidate status")
    inputs = manifest.get("input_sha256")
    require(isinstance(inputs, dict), "graph manifest input_sha256 must be an object")
    require(set(inputs) == EXPECTED_INPUTS, "graph manifest input list is incomplete or contains unexpected paths")
    root_resolved = root.resolve()
    seen = set()
    for relative, expected_digest in inputs.items():
        require(isinstance(relative, str) and relative, "graph manifest input path must be a non-empty string")
        relative_path = Path(relative)
        require(not relative_path.is_absolute() and ".." not in relative_path.parts and "." not in relative_path.parts,
                f"unsafe graph manifest input path: {relative}")
        normalized = relative_path.as_posix()
        require(normalized not in seen, f"duplicate graph manifest input path: {relative}")
        seen.add(normalized)
        path = root / relative_path
        try:
            resolved = path.resolve(strict=True)
            resolved.relative_to(root_resolved)
        except (OSError, ValueError):
            require(False, f"graph manifest input path escapes or is missing: {relative}")
        require(path.is_file(), f"graph manifest input is not a file: {relative}")
        require(isinstance(expected_digest, str) and len(expected_digest) == 64
                and all(ch in "0123456789abcdef" for ch in expected_digest),
                f"malformed graph manifest input digest: {relative}")
        actual_digest = sha256(path.read_bytes()).hexdigest()
        require(actual_digest == expected_digest, f"graph manifest input digest differs: {relative}")


def main() -> None:
    graph_path = ROOT / "bundle/graph.nq"
    manifest_path = ROOT / "bundle/manifest.json"
    source_manifest = read_json(ROOT / "source/manifest.json")
    register = read_json(ROOT / "docs/research/vocabulary-register.json")
    crosswalk = read_json(ROOT / "docs/research/crosswalk.json")
    coverage = read_json(ROOT / "docs/research/crosswalk-coverage.json")
    eu_catalogue = read_json(ROOT / "docs/research/eu-eprocurement-catalogue.json")
    glossary = read_json(ROOT / "docs/research/glossary.json")
    require(graph_path.is_file(), "bundle/graph.nq is missing; run scripts/build_graph.py --write first")
    require(manifest_path.is_file(), "bundle/manifest.json is missing; run scripts/build_graph.py --write first")
    manifest = read_json(manifest_path)
    verify_graph_manifest_inputs(manifest)

    # Source manifest inventory is the pinned boundary for the imported assets.
    groups = {row["id"]: row for row in source_manifest["groups"]}
    expected_groups = {"ocds-1.1.5", "eforms-sdk-1.16.1-metadata", "epo-5.2.0", "gds-lgam-2026-12-26", "lgts-fork-2bada8b"}
    require(set(groups) == expected_groups, "pinned source manifest group IDs changed")
    expected_files = {
        "ocds-1.1.5": 18,
        "eforms-sdk-1.16.1-metadata": 2,
        "epo-5.2.0": 100,
        "gds-lgam-2026-12-26": 1,
        "lgts-fork-2bada8b": 7,
    }
    for group_id, count in expected_files.items():
        files = groups[group_id]["files"]
        require(len(files) == count, f"source manifest {group_id} expected {count} pinned files, found {len(files)}")
        for row in files:
            path = ROOT / row["path"]
            require(path.is_file(), f"pinned source file missing: {row['path']}")
            data = path.read_bytes()
            require(len(data) == row["bytes"], f"pinned source byte count changed: {row['path']}")
            require(sha256(data).hexdigest() == row["sha256"], f"pinned source digest changed: {row['path']}")
    epo_turtle_files = [row for row in groups["epo-5.2.0"]["files"] if row["path"].endswith(".ttl")]
    require(len(epo_turtle_files) == 42, f"ePO manifest has {len(epo_turtle_files)} Turtle modules, expected 42")
    excluded = source_manifest.get("excluded_components", [])
    require(len(excluded) == 1, "source manifest must contain one excluded component")
    currency = excluded[0]
    require(currency["id"] == "ocds-currency-iso-4217" and currency["observed_rows"] == 302, "ISO 4217 currency exclusion boundary changed")
    require(currency["source_url"].endswith("/codelists/currency.csv"), "excluded currency source URL changed")
    require(len(currency["source_sha256"]) == 64 and all(ch in "0123456789abcdef" for ch in currency["source_sha256"]), "excluded currency source digest is malformed")
    require(currency["source_bytes"] > 0, "excluded currency source byte count is missing")

    records = register["records"]
    require(len(records) == register["reconciliation"]["candidate_records"], "vocabulary register denominator does not reconcile")
    require(len({row["id"] for row in records}) == len(records), "duplicate vocabulary register IDs")
    require(len(crosswalk["assertions"]) == 75, "crosswalk assertion count must be 75")
    require(len({row["id"] for row in crosswalk["assertions"]}) == 75, "crosswalk assertion IDs are not unique")
    require(len(eu_catalogue["assets"]) == 75, "official EU index asset count changed")
    require(len(glossary["entries"]) == 33, "working glossary term count changed")

    dataset = Dataset()
    dataset.parse(graph_path, format="nquads")
    dataset.default_union = True
    quads = list(dataset.quads((None, None, None, None)))
    require(len(quads) == manifest["quad_count"], "quad count differs from graph manifest")
    require(len(graph_path.read_bytes()) == manifest["graph_bytes"], "graph byte count differs from graph manifest")
    require(sha256(graph_path.read_bytes()).hexdigest() == manifest["graph_sha256"], "graph digest differs from graph manifest")
    counts = manifest["counts"]

    # Manifest source totals and graph totals must agree for every required family.
    expected_count_pairs = {
        "inventory_entries": len(records),
        "crosswalk_coverage_records": len(records),
        "eu_eprocurement_assets": 75,
        "glossary_concepts": 33,
        "ocds_schemes": 19,
        "ocds_terms": 140,
        "ocds_excluded_currency_rows": 302,
        "eforms_schemes": 273,
        "lgam-2026-12-26_concepts": 100,
        "lgts-2bada8b_concepts": 177,
        "epo_files": 42,
        "crosswalk_assertions": 75,
    }
    for key, expected in expected_count_pairs.items():
        require(counts.get(key) == expected, f"manifest count {key} expected {expected}, got {counts.get(key)!r}")

    # Every inventory record is represented as a named, labelled graph entry.
    inventory_nodes = {URIRef(BASE + "entry/" + row["id"]) for row in records}
    for node in inventory_nodes:
        require((node, RDF.type, O.InventoryEntry) in dataset, f"inventory entry missing from graph: {node}")
        require(any(dataset.objects(node, SKOS.prefLabel)) or any(dataset.objects(node, RDFS.label)), f"inventory entry has no label: {node}")
    eu_uris = {row["dataset_uri"] for row in eu_catalogue["assets"]}
    represented_eu_uris = {str(obj) for _, _, obj in dataset.triples((None, O.euDataset, None))}
    require(represented_eu_uris == eu_uris, "official EU asset URIs do not reconcile with graph inventory")
    glossary_ids = {row["id"] for row in glossary["entries"]}
    require(len(glossary_ids) == 33, "working glossary has duplicate identifiers")
    for ident in glossary_ids:
        node = URIRef(BASE + "glossary/" + ident)
        require((node, RDF.type, SKOS.Concept) in dataset, f"working glossary node missing: {ident}")
        require(any(dataset.objects(node, SKOS.definition)), f"working glossary definition missing: {ident}")
    require(coverage["record_count"] == len(records), "crosswalk coverage denominator differs")
    require({row["id"] for row in coverage["records"]} == {row["id"] for row in records},
            "crosswalk coverage IDs differ from register")
    for row in coverage["records"]:
        node = URIRef(BASE + "entry/" + row["id"])
        require((node, O.crosswalkCoverageStatus, Literal(row["coverage_status"])) in dataset,
                f"crosswalk coverage status missing: {row['id']}")
        for ident in row["assertion_ids"]:
            require((node, O.hasMappingAssertion, URIRef(BASE + "mapping/" + ident)) in dataset,
                    f"crosswalk coverage edge missing: {row['id']} -> {ident}")
        if not row["assertion_ids"]:
            require(any(dataset.objects(node, O.unmappedReason)),
                    f"unmapped reason missing from graph: {row['id']}")

    # OCDS terms and eForms metadata-only schemes are counted from the graph itself.
    ocds_schemes = {s for s in dataset.subjects(RDF.type, SKOS.ConceptScheme) if str(s).startswith(BASE + "scheme/ocds-1.1.5/")}
    ocds_terms = {s for s in dataset.subjects(RDF.type, SKOS.Concept) if str(s).startswith(BASE + "term/ocds-1.1.5/")}
    require(len(ocds_schemes) == 19, f"graph has {len(ocds_schemes)} OCDS lists, expected 19")
    require(len(ocds_terms) == 140, f"graph has {len(ocds_terms)} OCDS terms, expected 140")
    currency_scheme = URIRef(BASE + "scheme/ocds-1.1.5/currency")
    require((currency_scheme, O.termImportStatus, Literal("metadata-only")) in dataset, "ISO 4217 currency scheme is not marked metadata-only")
    require((currency_scheme, O.observedSourceRowCount, Literal(302)) in dataset, "currency observed row count is not recorded as 302")
    require(not any(str(s).startswith(BASE + "term/ocds-1.1.5/currency/") for s in ocds_terms), "ISO 4217 currency concept terms were imported")
    eforms_schemes = {s for s in dataset.subjects(RDF.type, SKOS.ConceptScheme) if str(s).startswith(BASE + "scheme/eforms-1.16.1/")}
    require(len(eforms_schemes) == 273, f"graph has {len(eforms_schemes)} eForms scheme metadata nodes, expected 273")
    require(all((s, O.termImportStatus, Literal("metadata-only")) in dataset for s in eforms_schemes), "an eForms scheme is not marked metadata-only")
    require(not any(str(s).startswith(BASE + "term/eforms-1.16.1/") for s in dataset.subjects(RDF.type, SKOS.Concept)), "eForms terms were imported despite metadata-only boundary")

    # Local and GDS taxonomies are bounded to the reviewed snapshots.
    for family, expected in (("lgam-2026-12-26", 100), ("lgts-2bada8b", 177)):
        nodes = {s for s in dataset.subjects(RDF.type, SKOS.Concept) if str(s).startswith(BASE + "term/" + family + "/")}
        require(len(nodes) == expected, f"{family} has {len(nodes)} terms, expected {expected}")

    # ePO files are separate named graphs and each is tied to the ePO inventory entry.
    epo_graphs = {g for _, _, _, g in quads if str(g).startswith(BASE + "graph/epo-5.2.0/")}
    require(len(epo_graphs) == 42, f"graph has {len(epo_graphs)} ePO named graphs, expected 42")
    epo_entry = URIRef(BASE + "entry/eu-epo-5.2.0")
    require(all((g, DCTERMS.isPartOf, epo_entry) in dataset for g in epo_graphs), "an ePO named graph is not attributed to the ePO inventory entry")
    require(all((g, DCTERMS.license, URIRef("https://eupl.eu/")) in dataset for g in epo_graphs),
            "an ePO named graph lacks its file-evidenced EUPL 1.2 licence")
    require(all(any(isinstance(value, Literal) and "European Union Public Licence v1.2" in str(value)
                    for _, _, value in dataset.graph(g).triples((None, DCTERMS.license, None)))
                for g in epo_graphs), "an ePO source graph lacks its embedded EUPL 1.2 statement")
    require(not any(next(dataset.objects(g, O.licenceScopeReview), None) is not None for g in epo_graphs),
            "superseded ePO licence-scope review marker remains")

    # Candidate crosswalks stay reified. No asserted mapping predicate or sameAs is allowed.
    prohibited = {SKOS.exactMatch, SKOS.closeMatch, OWL.sameAs}
    for predicate in prohibited:
        require(not any(True for _ in dataset.triples((None, predicate, None))), f"direct mapping predicate present: {predicate}")
    mapping_nodes = {s for s in dataset.subjects(RDF.type, O.MappingAssertion)}
    require(len(mapping_nodes) == 75, f"graph has {len(mapping_nodes)} mapping assertions, expected 75")
    relation_values = {str(value) for node in mapping_nodes for value in dataset.objects(node, O.relation)}
    require("closeMatch" in relation_values, "candidate closeMatch assertion is absent")

    # WCC local account/cost codes are an explicit negative control against CPV inference.
    wcc = next((row for row in crosswalk["assertions"] if row["id"] == "CW-WCC-CODES-CPV-NEGATIVE-CONTROL"), None)
    require(wcc is not None, "WCC negative-control assertion missing from crosswalk")
    require(wcc["source_ref"] == "wcc-payment-local-codes" and wcc["target_ref"] == "cpv-main-2008", "WCC negative-control endpoints changed")
    require(wcc["relation"] == "no-mapping-asserted" and "unmapped" in wcc["status"].lower(), "WCC code-to-CPV safeguard is not explicitly unmapped")
    wcc_node = URIRef(BASE + "mapping/CW-WCC-CODES-CPV-NEGATIVE-CONTROL")
    require((wcc_node, O.relation, Literal("no-mapping-asserted")) in dataset, "WCC negative-control assertion absent from graph")
    require(not any("wcc-payment-local-codes" in str(obj) and "cpv-main-2008" in str(obj) for _, pred, obj in dataset.triples((None, None, None)) if pred in prohibited), "WCC local codes have a direct CPV mapping")

    print(json.dumps({"status": "passed", "quads": len(quads), **expected_count_pairs}, sort_keys=True))


if __name__ == "__main__":
    main()
