#!/usr/bin/env python3
"""Run bounded machine checks for selected procurement gold questions.

These checks verify graph structure and explicit safeguards. They do not
validate policy interpretations, completeness, accessibility or user utility.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from rdflib import Dataset, Graph, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, SKOS

from audit_fork_classifiers import report as fork_classifier_report


ROOT = Path(__file__).resolve().parents[1]
GRAPH_PATH = ROOT / "bundle/graph.nq"
MANIFEST_PATH = ROOT / "bundle/manifest.json"
GOLD_PATH = ROOT / "docs/evaluation/gold-questions.json"
REPORT_PATH = ROOT / "bundle/evaluation.json"
BASE = "https://chris-page-gov.github.io/okf-gov-procurement/id/"
O = Namespace(BASE + "vocab#")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_checks() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    gold = json.loads(GOLD_PATH.read_text(encoding="utf-8"))
    dataset = Dataset()
    dataset.parse(GRAPH_PATH, format="nquads")
    graph = Graph()
    for subject, predicate, obj, _context in dataset.quads((None, None, None, None)):
        graph.add((subject, predicate, obj))

    def has(subject, predicate, obj=None) -> bool:
        return next(graph.triples((subject, predicate, obj)), None) is not None

    def objects(subject, predicate) -> set:
        return set(graph.objects(subject, predicate))

    def subjects_of_type(value) -> set:
        return set(graph.subjects(RDF.type, value))

    def one(subject, predicate):
        values = objects(subject, predicate)
        if len(values) != 1:
            raise ValueError(f"expected one {predicate} value for {subject}, found {len(values)}")
        return next(iter(values))

    mapping_nodes = subjects_of_type(O.MappingAssertion)
    expected_map_count = manifest["counts"]["crosswalk_assertions"]
    if len(mapping_nodes) != expected_map_count:
        raise ValueError(f"mapping count mismatch: {len(mapping_nodes)} != {expected_map_count}")
    linked_endpoints = 0
    unresolved_field_endpoints: set[URIRef] = set()
    for mapping in mapping_nodes:
        for prop in (O.sourceEntity, O.targetEntity):
            endpoint = one(mapping, prop)
            if has(endpoint, None, None):
                linked_endpoints += 1
            elif str(endpoint).startswith(BASE + "field-candidate/"):
                unresolved_field_endpoints.add(endpoint)
                if not any(word in str(one(mapping, O.status)).casefold() for word in ("candidate", "unverified", "unmapped")):
                    raise ValueError(f"unresolved field endpoint lacks a review status: {mapping}")
            else:
                raise ValueError(f"mapping endpoint has no graph description: {endpoint}")
        if not objects(mapping, DCTERMS.source):
            raise ValueError(f"mapping has no evidence links: {mapping}")

    checks: list[dict] = []

    # GQ-001: the WCC-payment to CPV relationship is an explicit negative control.
    negative = URIRef(BASE + "mapping/CW-WCC-CODES-CPV-NEGATIVE-CONTROL")
    wcc = one(negative, O.sourceEntity)
    cpv = one(negative, O.targetEntity)
    if str(one(negative, O.relation)) != "no-mapping-asserted":
        raise ValueError("WCC-to-CPV negative control changed relation")
    direct_mapping_predicates = {
        SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch, SKOS.narrowMatch,
        SKOS.relatedMatch, OWL.sameAs,
    }
    direct_links = [(predicate, obj) for predicate in direct_mapping_predicates
                    for obj in graph.objects(wcc, predicate) if obj == cpv]
    if direct_links:
        raise ValueError("WCC-to-CPV negative control also has a direct mapping triple")
    checks.append({"question_id": "GQ-001", "status": "machine_pass",
                   "checks": ["negative-control mapping retains no-mapping-asserted",
                              "WCC and CPV endpoints resolve to described graph nodes",
                              "no direct equivalence/mapping predicate joins the endpoints"],
                   "human_review": "Confirm source-code meaning and any future mapping with WCC finance/data owners and CPV experts."})

    # GQ-004: GDS and local fork taxonomies remain distinct, separately sourced sets.
    gds_prefix = URIRef(BASE + "term/lgam-2026-12-26/")
    lgts_prefix = URIRef(BASE + "term/lgts-2bada8b/")
    gds_terms = {s for s in subjects_of_type(SKOS.Concept) if str(s).startswith(str(gds_prefix))}
    lgts_terms = {s for s in subjects_of_type(SKOS.Concept) if str(s).startswith(str(lgts_prefix))}
    if len(gds_terms) != 100 or len(lgts_terms) != 177:
        raise ValueError(f"LGAM row counts changed: GDS={len(gds_terms)}, LGTS={len(lgts_terms)}")
    gds_sources = {str(one(term, DCTERMS.source)) for term in gds_terms}
    lgts_sources = {str(one(term, DCTERMS.source)) for term in lgts_terms}
    if gds_sources == lgts_sources or not all("architecture.cddo.cabinetoffice.gov.uk" in x for x in gds_sources):
        raise ValueError("GDS/local LGAM source identities are not separated")
    if not all("github.com/chris-page-gov/lg-transparency-spend/blob/" in x for x in lgts_sources):
        raise ValueError("LGTS terms lack pinned fork source links")
    across = [(s, p, o) for s in gds_terms for p in direct_mapping_predicates
              for o in graph.objects(s, p) if o in lgts_terms]
    if across:
        raise ValueError("GDS and LGTS concepts have direct equivalence/mapping triples")
    checks.append({"question_id": "GQ-004", "status": "machine_pass",
                   "checks": ["GDS snapshot has 100 concepts and pinned GDS source links",
                              "local fork has 177 concepts and pinned fork source links",
                              "no direct equivalence/mapping triple joins the two sets"],
                   "human_review": "Verify publisher/authority status, snapshot date, derivation evidence and the scope of the GDS OGL statement."})

    # GQ-006: OCDS component rights exclusions are represented in the graph.
    ocds_schemes = {s for s in subjects_of_type(SKOS.ConceptScheme)
                    if str(s).startswith(BASE + "scheme/ocds-1.1.5/")}
    ocds_terms = {s for s in subjects_of_type(SKOS.Concept)
                  if str(s).startswith(BASE + "term/ocds-1.1.5/")}
    currency = URIRef(BASE + "scheme/ocds-1.1.5/currency")
    currency_status = str(one(currency, O.termImportStatus))
    if len(ocds_schemes) != 19 or len(ocds_terms) != 140:
        raise ValueError(f"OCDS counts changed: schemes={len(ocds_schemes)}, terms={len(ocds_terms)}")
    if currency_status != "metadata-only" or int(one(currency, O.observedSourceRowCount)) != 302:
        raise ValueError("OCDS currency exclusion metadata changed")
    if any(currency in objects(term, SKOS.inScheme) for term in ocds_terms):
        raise ValueError("currency terms unexpectedly imported")
    if "ISO 4217 full currency collection" not in manifest["rights_gaps"]:
        raise ValueError("ISO 4217 collection no longer recorded as a rights gap")
    checks.append({"question_id": "GQ-006", "status": "machine_pass",
                   "checks": ["19 OCDS schemes and 140 admitted terms reconcile",
                              "currency scheme is metadata-only with 302 observed source rows",
                              "no currency term nodes are imported and manifest retains rights gap"],
                   "human_review": "Confirm licence scope and component provenance with rights holders; machine presence cannot grant reuse permission."})

    # GQ-007: eForms catalogue metadata remains distinct from component terms.
    eforms_schemes = {s for s in subjects_of_type(SKOS.ConceptScheme)
                      if str(s).startswith(BASE + "scheme/eforms-1.16.1/")}
    if len(eforms_schemes) != 273:
        raise ValueError(f"eForms scheme count changed: {len(eforms_schemes)}")
    for scheme in eforms_schemes:
        if str(one(scheme, O.termImportStatus)) != "metadata-only":
            raise ValueError(f"eForms scheme not marked metadata-only: {scheme}")
        if not objects(scheme, O.componentRightsReview):
            raise ValueError(f"eForms scheme lacks component rights review status: {scheme}")
    eforms_term_schemes = {scheme for term in subjects_of_type(SKOS.Concept)
                           for scheme in objects(term, SKOS.inScheme)
                           if str(scheme).startswith(BASE + "scheme/eforms-1.16.1/")}
    if eforms_term_schemes:
        raise ValueError("eForms component term nodes found despite metadata-only status")
    checks.append({"question_id": "GQ-007", "status": "machine_pass",
                   "checks": ["273 eForms lists are present as metadata schemes",
                              "every list carries metadata-only and component-review markers",
                              "no eForms component term nodes are imported"],
                   "human_review": "Review the exact eForms component files, licences and third-party terms for each intended reuse operation."})

    # GQ-009: compare the pinned code paths statically, without executing PHP.
    fork_audit = fork_classifier_report()
    audit_bytes = (json.dumps(fork_audit, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    if (ROOT / "bundle/fork-classifier-audit.json").read_bytes() != audit_bytes:
        raise ValueError("fork classifier audit report is stale")
    rule_counts = {name: row["rule_key_count"] for name, row in fork_audit["classification_paths"].items()}
    if rule_counts != {"fetch_contracts.php": 46, "import_fts.php": 34, "refresh_fts.php": 32}:
        raise ValueError(f"fork FTS classifier rule counts changed: {rule_counts}")
    if fork_audit["all_rule_key_sets_identical"]:
        raise ValueError("fork FTS classifier rule-key sets unexpectedly became identical")
    gates = {tuple(row["cpv_divisions_used_as_gate"]) for row in fork_audit["classification_paths"].values()}
    if gates != {("30", "32", "48", "64", "72", "73")}:
        raise ValueError("fork FTS classifier CPV gates changed")
    checks.append({"question_id": "GQ-009", "status": "machine_pass",
                   "checks": ["three pinned PHP rule tables contain 46, 34 and 32 distinct keys",
                              "all three have the same six CPV division gates",
                              "rule-key sets differ; source files are hash checked and never executed"],
                   "human_review": "Run a fixed notice fixture through each real import/refresh path before claiming behavioural differences or parity."})

    # GQ-010: website editorial rights never turn the EU catalogue into terms.
    eu_assets = {s for s, _, _ in graph.triples((None, O.euDataset, None))}
    if len(eu_assets) != 75:
        raise ValueError(f"EU eProcurement asset count changed: {len(eu_assets)}")
    if sum(bool(objects(s, O.euAssetLicenceDisplay)) for s in eu_assets) != 7:
        raise ValueError("EU asset licence-display observation changed")
    if any(str(one(s, O.term_import_status)) != "none" for s in eu_assets):
        raise ValueError("an EU asset has imported terms without an updated rights decision")
    if any(s in eu_assets for term in subjects_of_type(SKOS.Concept) for s in objects(term, SKOS.inScheme)):
        raise ValueError("an EU catalogue entry has term concepts despite the metadata-only boundary")
    eu_sdk_links = {s for s in mapping_nodes
                    if str(one(s, O.relation)) == "same-codelist-identifier-in-sdk-catalogue"}
    if len(eu_sdk_links) != 67:
        raise ValueError("EU-to-SDK metadata link count changed")
    epo_graphs = {s for s in subjects_of_type(O.SourceGraph)
                  if str(s).startswith(BASE + "graph/epo-5.2.0/")}
    if len(epo_graphs) != 42 or any(objects(s, O.licenceScopeReview) or
                                     objects(s, DCTERMS.license) != {URIRef("https://eupl.eu/")}
                                     for s in epo_graphs):
        raise ValueError("ePO Turtle file-level EUPL statement is not reflected in the graph")
    if "EU Vocabularies asset-specific term rights" not in manifest["rights_gaps"]:
        raise ValueError("EU asset rights gap missing from manifest")
    checks.append({"question_id": "GQ-010", "status": "machine_pass",
                   "checks": ["75 EU assets are catalogue entries with no imported terms",
                              "seven asset pages display a licence field; the remainder are unresolved",
                              "67 new EU-to-SDK links remain reified metadata relationships",
                              "each of 42 ePO Turtle modules carries its file-evidenced EUPL 1.2 licence"],
                   "human_review": "Confirm each desired EU authority-list asset with the Publications Office rights team before importing terms; review ePO attribution and EUPL obligations before a reusable release."})

    selected = {row["question_id"] for row in checks}
    all_ids = [row["id"] for row in gold["gold_questions"]]
    if len(all_ids) != len(set(all_ids)) or not selected <= set(all_ids):
        raise ValueError("gold question identities changed or selected check is missing")
    human_only = [identifier for identifier in all_ids if identifier not in selected]
    return {
        "schema": "okf-procurement-gold-evaluation.v1",
        "status": "machine-structural-checks-passed",
        "graph_sha256": sha256(GRAPH_PATH),
        "gold_questions_sha256": sha256(GOLD_PATH),
        "fork_audit_sha256": sha256(ROOT / "bundle/fork-classifier-audit.json"),
        "gold_schema": gold["schema"],
        "question_coverage": {"total": len(all_ids), "machine_checked": len(selected),
                              "human_review_only": len(human_only),
                              "human_review_only_ids": human_only},
        "checks": checks,
        "global_invariants": {
            "nquads": manifest["quad_count"],
            "mapping_assertions": len(mapping_nodes),
            "described_mapping_endpoints": linked_endpoints,
            "explicit_unresolved_field_candidates": len(unresolved_field_endpoints),
            "all_mapping_assertions_have_source_links": True,
        },
        "limitations": [
            "These checks validate graph structure and explicit safeguards only.",
            "They do not establish policy correctness, legal applicability, source completeness, rights permission or user utility.",
            "Gold answers remain draft fixtures and require subject-matter and user review.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="write deterministic bundle/evaluation.json")
    mode.add_argument("--check", action="store_true", help="compare report with deterministic expected output")
    args = parser.parse_args()
    report = (json.dumps(run_checks(), ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    if args.write:
        REPORT_PATH.write_bytes(report)
        print(f"wrote {REPORT_PATH.relative_to(ROOT)}")
        return 0
    if not REPORT_PATH.exists() or REPORT_PATH.read_bytes() != report:
        print("evaluation report is missing or differs; run scripts/evaluate_gold.py --write", file=sys.stderr)
        return 1
    print("gold evaluation report matches deterministic graph checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
