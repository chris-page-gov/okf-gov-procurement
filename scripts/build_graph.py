#!/usr/bin/env python3
"""Build a bounded, provenance-bearing procurement vocabulary graph.

The source snapshot is local and hash-checked. RDF is parsed without following
remote imports or contexts. Candidate crosswalks remain reified proposals.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import quote

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.compare import to_canonical_graph
from rdflib.namespace import DCTERMS, RDF, RDFS, SKOS
from rdflib.plugins.serializers.nquads import _nq_row

from source_terms import extract_gds_lgam, extract_lgts


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://chris-page-gov.github.io/okf-gov-procurement/id/"
O = Namespace(BASE + "vocab#")
CATALOGUE_GRAPH = URIRef(BASE + "graph/catalogue")
LICENSES = {
    "ocds": URIRef("https://www.apache.org/licenses/LICENSE-2.0"),
    "eforms": URIRef("https://creativecommons.org/licenses/by/4.0/"),
    "epo": URIRef("https://eupl.eu/"),
    "lgam": URIRef("https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"),
    "lgts": URIRef("https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/LICENSE"),
}
EPO_FILE_LICENCE = (
    "© European Union, 2014. Unless otherwise noted, the reuse of the Ontology "
    "is authorised under the European Union Public Licence v1.2 (https://eupl.eu/)."
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def iri(path: str) -> URIRef:
    return URIRef(BASE + quote(path, safe="/.-_~"))


def title(identifier: str) -> str:
    return re.sub(r"([a-z])([A-Z])", r"\1 \2", identifier).replace("-", " ").strip().capitalize()


def add(quads: list, subject, predicate, obj, graph=CATALOGUE_GRAPH) -> None:
    quads.append((subject, predicate, obj, graph))


def add_source_inventory(quads: list, counts: Counter) -> dict[str, URIRef]:
    register = json.loads((ROOT / "docs/research/vocabulary-register.json").read_text(encoding="utf-8"))
    records = register["records"]
    if len(records) != register["reconciliation"]["candidate_records"]:
        raise ValueError("source register denominator does not reconcile")
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("duplicate source register identifier")
    result = {}
    concept_scheme_kinds = {
        "controlled-vocabulary", "architecture-taxonomy", "local-taxonomy",
        "industry-classification", "reporting-classification",
        "implementation-codelists", "vocabulary-family",
    }
    for row in records:
        node = iri("entry/" + row["id"])
        result[row["id"]] = node
        add(quads, node, RDF.type, O.InventoryEntry)
        if row["record_kind"] in concept_scheme_kinds:
            add(quads, node, RDF.type, SKOS.ConceptScheme)
        add(quads, node, RDFS.label, Literal(row["name"], lang="en-GB"))
        add(quads, node, DCTERMS.source, URIRef(row["source_url"]))
        add(quads, node, DCTERMS.hasVersion, Literal(row["version"]))
        for key in ("record_kind", "applicability", "rights_category", "term_import_status"):
            add(quads, node, O[key], Literal(row[key]))
        add(quads, node, O.rightsNote, Literal(row["rights_status"], lang="en-GB"))
        if row.get("eu_dataset_uri"):
            add(quads, node, O.euDataset, URIRef(row["eu_dataset_uri"]))
            add(quads, node, O.euCatalogueAsset, URIRef(row["eu_catalogue_asset_url"]))
            add(quads, node, O.euAssetVersion, Literal(row["eu_asset_version"]))
            add(quads, node, O.euDatasetType, Literal(row["eu_dataset_type"]))
            if row["eu_asset_licence_display"]:
                add(quads, node, O.euAssetLicenceDisplay, Literal(row["eu_asset_licence_display"]))
            counts["eu_eprocurement_assets"] += 1
        counts["inventory_entries"] += 1
    return result


def add_ocds(quads: list, counts: Counter, inventory: dict[str, URIRef]) -> dict[str, URIRef]:
    root = ROOT / "source/ocds/1.1.5/codelists"
    base_url = "https://standard.open-contracting.org/schema/1__1__5/codelists/"
    schemes = {}
    for path in sorted(root.glob("*.csv")):
        name = path.stem
        scheme = iri("scheme/ocds-1.1.5/" + name)
        schemes[name] = scheme
        add(quads, scheme, RDF.type, SKOS.ConceptScheme)
        add(quads, scheme, SKOS.prefLabel, Literal(f"OCDS {title(name)}", lang="en-GB"))
        add(quads, scheme, DCTERMS.isPartOf, inventory["ocds-1.1.5-codelists"])
        add(quads, scheme, DCTERMS.source, URIRef(base_url + path.name))
        add(quads, scheme, DCTERMS.hasVersion, Literal("1.1.5"))
        add(quads, scheme, DCTERMS.license, LICENSES["ocds"])
        counts["ocds_schemes"] += 1
        rows = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
        codes = set()
        for row in rows:
            code = row["Code"]
            if not code or code in codes:
                raise ValueError(f"duplicate or empty OCDS code in {path.name}: {code!r}")
            codes.add(code)
            term = iri(f"term/ocds-1.1.5/{name}/{code}")
            add(quads, term, RDF.type, SKOS.Concept)
            add(quads, term, SKOS.inScheme, scheme)
            add(quads, term, SKOS.notation, Literal(code))
            add(quads, term, SKOS.prefLabel, Literal(row.get("Title") or code, lang="en-GB"))
            if row.get("Description"):
                add(quads, term, SKOS.definition, Literal(row["Description"], lang="en-GB"))
            if row.get("Deprecated"):
                add(quads, term, O.deprecationSourceValue, Literal(row["Deprecated"]))
            add(quads, term, DCTERMS.source, URIRef(base_url + path.name))
            counts["ocds_terms"] += 1
    # The nineteenth indexed list embeds an ISO 4217 currency collection.
    # Preserve its source identity and observed denominator without copying
    # the collection pending an affirmative component rights decision.
    source_manifest = json.loads((ROOT / "source/manifest.json").read_text(encoding="utf-8"))
    excluded = source_manifest.get("excluded_components", [])
    if len(excluded) != 1 or excluded[0]["id"] != "ocds-currency-iso-4217" or excluded[0]["observed_rows"] != 302:
        raise ValueError("currency exclusion metadata changed")
    currency = iri("scheme/ocds-1.1.5/currency")
    schemes["currency"] = currency
    add(quads, currency, RDF.type, SKOS.ConceptScheme)
    add(quads, currency, SKOS.prefLabel, Literal("OCDS currency list (ISO 4217)", lang="en-GB"))
    add(quads, currency, DCTERMS.isPartOf, inventory["ocds-1.1.5-codelists"])
    add(quads, currency, DCTERMS.source, URIRef(excluded[0]["source_url"]))
    add(quads, currency, DCTERMS.hasVersion, Literal("1.1.5"))
    add(quads, currency, O.termImportStatus, Literal("metadata-only"))
    add(quads, currency, O.componentRightsReview, Literal("ISO 4217 full collection redistribution unresolved"))
    add(quads, currency, O.observedSourceRowCount, Literal(302))
    counts["ocds_schemes"] += 1
    counts["ocds_excluded_currency_rows"] = 302
    if counts["ocds_schemes"] != 19 or counts["ocds_terms"] != 140:
        raise ValueError("OCDS codelist denominator changed")
    return schemes


def add_eforms(quads: list, counts: Counter, inventory: dict[str, URIRef]) -> dict[str, URIRef]:
    data = json.loads((ROOT / "source/eforms/1.16.1/codelists.json").read_text(encoding="utf-8"))
    rows = data["codelists"]
    if data["sdkVersion"] != "1.16.1" or len(rows) != 273:
        raise ValueError("eForms catalogue denominator changed")
    ids = {row["id"] for row in rows}
    if len(ids) != len(rows):
        raise ValueError("duplicate eForms list identifier")
    schemes = {row["id"]: iri("scheme/eforms-1.16.1/" + row["id"]) for row in rows}
    for row in sorted(rows, key=lambda r: r["id"]):
        node = schemes[row["id"]]
        source = URIRef("https://github.com/OP-TED/eForms-SDK/blob/1ee66d305497d8848b7dd66d205e19e9bb1db958/codelists/codelists.json")
        add(quads, node, RDF.type, SKOS.ConceptScheme)
        add(quads, node, SKOS.prefLabel, Literal(title(row["id"]), lang="en-GB"))
        add(quads, node, SKOS.definition, Literal(row["description"], lang="en"))
        add(quads, node, SKOS.notation, Literal(row["id"]))
        add(quads, node, DCTERMS.isPartOf, inventory["eu-eforms-sdk-1.16.1"])
        add(quads, node, DCTERMS.source, source)
        add(quads, node, DCTERMS.hasVersion, Literal(row["version"]))
        # The SDK catalogue is CC BY; its referenced component code lists
        # need their own rights decision before term-level publication.
        add(quads, node, O.metadataLicence, LICENSES["eforms"])
        add(quads, node, O.termImportStatus, Literal("metadata-only"))
        add(quads, node, O.componentRightsReview, Literal("required-before-term-import"))
        if "parentId" in row:
            if row["parentId"] not in schemes:
                raise ValueError(f"unresolved eForms parent list: {row['parentId']}")
            add(quads, node, DCTERMS.isPartOf, schemes[row["parentId"]])
        counts["eforms_schemes"] += 1
    return schemes


def add_taxonomy(quads: list, counts: Counter, rows: list[dict], family: str,
                 inventory_node: URIRef, licence: URIRef) -> dict[str, URIRef]:
    concepts = {row["id"]: iri(f"term/{family}/{row['id']}") for row in rows}
    if len(concepts) != len(rows):
        raise ValueError(f"duplicate {family} concept identity")
    scheme = iri("scheme/" + family)
    add(quads, scheme, RDF.type, SKOS.ConceptScheme)
    add(quads, scheme, SKOS.prefLabel, Literal("GDS Local LGAM snapshot" if family.startswith("lgam") else "LG Transparency Spend local LGAM categories", lang="en-GB"))
    add(quads, scheme, DCTERMS.isPartOf, inventory_node)
    add(quads, scheme, DCTERMS.license, licence)
    for row in rows:
        node = concepts[row["id"]]
        add(quads, node, RDF.type, SKOS.Concept)
        add(quads, node, SKOS.inScheme, scheme)
        add(quads, node, SKOS.prefLabel, Literal(row["label"], lang="en-GB"))
        add(quads, node, SKOS.notation, Literal(row["id"]))
        if row.get("description"):
            add(quads, node, SKOS.definition, Literal(row["description"], lang="en-GB"))
        if row.get("parent_id"):
            if row["parent_id"] not in concepts:
                raise ValueError(f"unresolved {family} parent: {row['parent_id']}")
            add(quads, node, SKOS.broader, concepts[row["parent_id"]])
        add(quads, node, DCTERMS.source, URIRef(row["source_url"]))
        add(quads, node, DCTERMS.license, licence)
        counts[family + "_concepts"] += 1
    return concepts


def add_epo(quads: list, counts: Counter, inventory: dict[str, URIRef]) -> None:
    root = ROOT / "source/epo/5.2.0/implementation"
    for path in sorted(root.rglob("*.ttl")):
        relative = path.relative_to(root).as_posix()
        graph_iri = iri("graph/epo-5.2.0/" + relative)
        source = URIRef("https://github.com/OP-TED/ePO/blob/2276eb5638bac5f66c80ec133bc6a24d0fdd5b76/implementation/" + relative)
        add(quads, graph_iri, RDF.type, O.SourceGraph)
        add(quads, graph_iri, DCTERMS.source, source)
        add(quads, graph_iri, DCTERMS.isPartOf, inventory["eu-epo-5.2.0"])
        source_graph = Graph().parse(path, format="turtle")
        file_licences = {str(value) for value in source_graph.objects(None, DCTERMS.license)}
        if file_licences != {EPO_FILE_LICENCE}:
            raise ValueError(f"ePO Turtle file licence differs from the pinned EUPL statement: {relative}")
        add(quads, graph_iri, DCTERMS.license, LICENSES["epo"])
        graph = to_canonical_graph(source_graph)
        prefix = digest(relative.encode("utf-8"))[:12] + "-"
        def unique(term):
            return BNode(prefix + str(term)) if isinstance(term, BNode) else term
        for subject, predicate, obj in graph:
            add(quads, unique(subject), unique(predicate), unique(obj), graph_iri)
            counts["epo_source_triples"] += 1
        counts["epo_files"] += 1
    if counts["epo_files"] != 42:
        raise ValueError("ePO Turtle file denominator changed")


def add_glossary(quads: list, counts: Counter, inventory: dict[str, URIRef]) -> None:
    data = json.loads((ROOT / "docs/research/glossary.json").read_text(encoding="utf-8"))
    if data.get("schema") != "urn:okf-gov-procurement:glossary:0.1":
        raise ValueError("unrecognised glossary schema")
    rows = data["entries"]
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("duplicate glossary identifier")
    scheme = iri("scheme/working-glossary-2026-12-27")
    add(quads, scheme, RDF.type, SKOS.ConceptScheme)
    add(quads, scheme, SKOS.prefLabel, Literal("Working procurement and technology glossary", lang="en-GB"))
    add(quads, scheme, O.reviewStatus, Literal("original-working-definitions-not-official"))
    for row in rows:
        node = iri("glossary/" + row["id"])
        add(quads, node, RDF.type, SKOS.Concept)
        add(quads, node, SKOS.inScheme, scheme)
        add(quads, node, SKOS.prefLabel, Literal(row["term"], lang="en-GB"))
        add(quads, node, SKOS.definition, Literal(row["definition"], lang="en-GB"))
        for ident in row["source_refs"]:
            if ident not in inventory:
                raise ValueError(f"unknown glossary source reference: {ident}")
            add(quads, node, O.contextSource, inventory[ident])
        counts["glossary_concepts"] += 1


def resolve_crosswalk_ref(ref: str, inventory: dict[str, URIRef],
                          eforms: dict[str, URIRef], gds: dict[str, URIRef],
                          lgts: dict[str, URIRef]) -> URIRef:
    if ref in inventory:
        return inventory[ref]
    if ref == "lgts:booking":
        return lgts["node/booking"]
    if ref == "gds-local-lgam#Booking":
        return gds["term/capabilities/booking"]
    prefix = "ocds-1.1.5-codelists#itemClassificationScheme/"
    if ref.startswith(prefix):
        code = ref.removeprefix(prefix)
        path = ROOT / "source/ocds/1.1.5/codelists/itemClassificationScheme.csv"
        if code not in {r["Code"] for r in csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig")))}:
            raise ValueError(f"unknown OCDS scheme identifier: {code}")
        return iri("term/ocds-1.1.5/itemClassificationScheme/" + code)
    prefix = "eu-eforms-sdk-1.16.1#codelist/"
    if ref.startswith(prefix):
        return eforms[ref.removeprefix(prefix)]
    if ref in {"uk-fts-notice-enums#notice-subject-matter-cpv",
               "uk-fts-notice-enums#supplementary-cpv-field"}:
        # Unresolved production fields are named review targets, not
        # properties asserted to exist in a live FTS schema.
        return iri("field-candidate/" + ref.replace("#", "/"))
    raise ValueError(f"unresolved crosswalk reference: {ref}")


def render() -> dict[str, bytes]:
    quads: list[tuple] = []
    counts: Counter = Counter()
    inventory = add_source_inventory(quads, counts)
    add_ocds(quads, counts, inventory)
    eforms = add_eforms(quads, counts, inventory)
    gds = extract_gds_lgam(ROOT / "source/gds-local/lgam/2026-12-26/index.html")
    lgts = extract_lgts(ROOT / "source/lgts/2bada8b/lgam_classify.php",
                        ROOT / "source/lgts/2bada8b/ct_lgam_app_types.sql")
    gds_nodes = add_taxonomy(quads, counts, gds, "lgam-2026-12-26", inventory["gds-local-lgam"], LICENSES["lgam"])
    lgts_nodes = add_taxonomy(quads, counts, lgts, "lgts-2bada8b", inventory["fork-lgam-categories"], LICENSES["lgts"])
    add_epo(quads, counts, inventory)
    add_glossary(quads, counts, inventory)
    # The authored crosswalk is integrated as qualified candidate assertions;
    # no SKOS mapping triple is emitted from an unreviewed suggestion.
    crosswalk = json.loads((ROOT / "docs/research/crosswalk.json").read_text(encoding="utf-8"))
    if crosswalk.get("schema") != "urn:okf-gov-procurement:crosswalk:0.1":
        raise ValueError("unrecognised crosswalk schema")
    assertion_ids = set()
    for row in crosswalk["assertions"]:
        if row["id"] in assertion_ids or not row["evidence_urls"]:
            raise ValueError("duplicate or unevidenced crosswalk assertion")
        assertion_ids.add(row["id"])
        node = iri("mapping/" + row["id"])
        add(quads, node, RDF.type, O.MappingAssertion)
        source_node = resolve_crosswalk_ref(row["source_ref"], inventory, eforms, gds_nodes, lgts_nodes)
        target_node = resolve_crosswalk_ref(row["target_ref"], inventory, eforms, gds_nodes, lgts_nodes)
        add(quads, node, O.sourceEntity, source_node)
        add(quads, node, O.targetEntity, target_node)
        for key in ("source_ref", "target_ref", "relation", "status", "rationale", "scope", "source_version", "target_version"):
            add(quads, node, O[key], Literal(row[key]))
        for url in row["evidence_urls"]:
            if not url.startswith("https://"):
                raise ValueError("crosswalk evidence must be HTTPS")
            add(quads, node, DCTERMS.source, URIRef(url))
        add(quads, node, O.reviewRequired, Literal(row["review_required"], lang="en-GB"))
        counts["crosswalk_assertions"] += 1

    coverage = json.loads((ROOT / "docs/research/crosswalk-coverage.json").read_text(encoding="utf-8"))
    if coverage.get("schema") != "urn:okf-gov-procurement:crosswalk-coverage:0.1":
        raise ValueError("unrecognised crosswalk coverage schema")
    register = json.loads((ROOT / "docs/research/vocabulary-register.json").read_text(encoding="utf-8"))
    registered = {row["id"]: row for row in register["records"]}
    if coverage["record_count"] != len(inventory) or coverage["assertion_count"] != len(assertion_ids):
        raise ValueError("crosswalk coverage denominator changed")
    if {row["id"] for row in coverage["records"]} != set(inventory):
        raise ValueError("crosswalk coverage record IDs differ from inventory")
    for row in coverage["records"]:
        source_row = registered[row["id"]]
        for key in ("name", "record_kind", "version", "source_url", "applicability",
                    "rights_category", "term_import_status"):
            if row[key] != source_row[key]:
                raise ValueError(f"crosswalk coverage is stale for {row['id']}: {key}")
        if not set(row["assertion_ids"]) <= assertion_ids:
            raise ValueError(f"crosswalk coverage has unknown assertion for {row['id']}")
        if not row["assertion_ids"] and not row["unmapped_reason"]:
            raise ValueError(f"unmapped record lacks a reason: {row['id']}")
        node = inventory[row["id"]]
        add(quads, node, O.crosswalkCoverageStatus, Literal(row["coverage_status"]))
        add(quads, node, O.crosswalkCoverageNote, Literal(row["coverage_note"], lang="en-GB"))
        add(quads, node, O.nextReviewer, Literal(row["next_reviewer"], lang="en-GB"))
        add(quads, node, O.nextReviewAction, Literal(row["next_review_action"], lang="en-GB"))
        if row["unmapped_reason"]:
            add(quads, node, O.unmappedReason, Literal(row["unmapped_reason"], lang="en-GB"))
        for ident in row["assertion_ids"]:
            add(quads, node, O.hasMappingAssertion, iri("mapping/" + ident))
        counts["crosswalk_coverage_records"] += 1

    # rdflib's N-Quads row writer escapes line breaks within literals.
    # Literal.n3() alone may emit Turtle-style multiline strings here.
    lines = sorted({_nq_row((s, p, o), g).rstrip("\n") for s, p, o, g in quads})
    graph_bytes = ("\n".join(lines) + "\n").encode("utf-8")
    inputs = {}
    for relative in ("source/manifest.json", "docs/research/vocabulary-register.json",
                     "docs/research/eu-eprocurement-catalogue.json", "docs/research/glossary.json",
                     "docs/research/crosswalk.json", "docs/research/crosswalk-coverage.json",
                     "domain-profile/domain-profile.json",
                     "scripts/build_graph.py", "scripts/source_terms.py"):
        inputs[relative] = digest((ROOT / relative).read_bytes())
    manifest = {
        "schema": "okf-gov-procurement-graph-manifest.v1",
        "status": "exploratory-candidate-not-approved-release",
        "okf_core": "0.3",
        "semantic_profile": "https://chris-page-gov.github.io/okf-explorer/profile/bundle-wiki/v2/",
        "graph_format": "application/n-quads",
        "graph_sha256": digest(graph_bytes),
        "graph_bytes": len(graph_bytes),
        "quad_count": len(lines),
        "counts": dict(sorted(counts.items())),
        "input_sha256": inputs,
        "rights_gaps": ["CPV main and supplementary full terms", "ISO 4217 full currency collection",
                        "UN CPC full terms",
                        "UNSPSC full terms", "GS1 GPC full terms",
                        "eForms component term lists pending individual review",
                        "EU Vocabularies asset-specific term rights"],
        "limitations": ["Candidate crosswalks are reified proposals only.",
                        "The registry is a declared candidate denominator, not a census of all world vocabularies.",
                        "No WCC spend or procurement transaction data is included.",
                        "The proposed local IRIs are not yet dereferenceable."],
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    index = f'''---\nokf_version: "0.3"\n---\n\n# Procurement vocabulary graph candidate\n\nThis bounded OKF 0.3 Markdown index accompanies an experimental RDF graph.\nThe [graph](graph.nq) has {len(lines):,} quads in named source and catalogue\ngraphs; the [manifest](manifest.json) binds its exact bytes and inputs. It is\nnot an approved ontology, complete international code-set release or official\nprocurement service.\n\nThe graph includes all {counts["inventory_entries"]} candidate inventory entries,\nmetadata for all {counts["eu_eprocurement_assets"]} official EU eProcurement table assets,\nall {counts["ocds_schemes"]} OCDS 1.1.5 codelists with {counts["ocds_terms"]} terms,\nmetadata for all {counts["eforms_schemes"]} eForms SDK 1.16.1 lists,\n{counts["glossary_concepts"]} original working glossary concepts,\nthe dated GDS LGAM and fork category snapshots, and 42 pinned ePO 5.2.0\nTurtle modules in separate named graphs. Every inventory entry has an explicit\ncrosswalk coverage disposition. Candidate crosswalks are qualified assertions;\nthey do not create direct SKOS match triples.\n\nRead the [source and rights boundary](../source/README.md),\n[vocabulary register](../docs/research/vocabulary-register.md),\n[crosswalk](../docs/research/crosswalk.md),\n[coverage matrix](../docs/research/crosswalk-coverage.md),\n[rights review](../docs/research/rights-review.md),\n[glossary](../docs/research/glossary.md) and\n[domain profile](../domain-profile/README.md) before interpreting a result.\n'''
    return {"bundle/graph.nq": graph_bytes, "bundle/manifest.json": manifest_bytes,
            "bundle/index.md": index.encode("utf-8")}


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = render()
    for relative, content in outputs.items():
        path = ROOT / relative
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        elif not path.is_file() or path.read_bytes() != content:
            raise SystemExit(f"generated output differs: {relative}")
    print(json.dumps({"status": "passed", "mode": "write" if args.write else "check",
                      "outputs": list(outputs)}, sort_keys=True))


if __name__ == "__main__":
    main()
