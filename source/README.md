# Bounded source snapshot

This directory contains public, versioned standards and taxonomy material for
an **experimental** procurement vocabulary graph. The [manifest](manifest.json)
records every acquired file, its byte count and SHA-256 digest. Run
`uv run --locked python scripts/check_source_manifest.py` from the repository
root before building a graph. The check does not verify a live publisher or
make a legal rights determination.

| Family | Included bytes | Rights basis and limit |
| --- | --- | --- |
| [OCDS 1.1.5](https://standard.open-contracting.org/schema/1__1__5/codelists/) | 18 CSV codelists with 140 rows; catalogue metadata for the nineteenth, currency | [OCDS governance](https://standard.open-contracting.org/latest/en/governance/) says schema assets are Apache 2.0. The excluded currency collection has 302 observed rows and references ISO 4217. [ISO's terms](https://www.iso.org/terms-conditions-licence-agreement.html) leave public redistribution of the whole collection unresolved; no currency term file or term graph is published. |
| [eForms SDK 1.16.1](https://github.com/OP-TED/eForms-SDK/tree/1ee66d305497d8848b7dd66d205e19e9bb1db958/codelists) | Catalogue metadata for all 273 declared lists; no `.gc` term files | The SDK repository carries CC BY 4.0. Component-level term reuse remains to be reviewed, particularly CPV and authority tables. |
| [ePO 5.2.0](https://github.com/OP-TED/ePO/tree/2276eb5638bac5f66c80ec133bc6a24d0fdd5b76/implementation) | Pinned 100-file implementation snapshot, including 42 Turtle files, restrictions and shapes | All 42 Turtle modules contain the same file-level EUPL v1.2 statement. The [root EUPL notice](epo/5.2.0/LICENSE-EUPL-1.2) is retained; the [README licence section](https://github.com/OP-TED/ePO/blob/v5.2.0/README.md#licence) distinguishes documents from code/scripts. Review obligations and exceptions before semantic release. The manifest checks bytes but does not prove the upstream tree is complete. |
| [GDS Local LGAM](https://architecture.cddo.cabinetoffice.gov.uk/gds-local/index.html) | HTML snapshot observed 26 December 2026 | Page footer states [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The model is explicitly evolving; this date and digest identify the extracted terms. |
| [LG Transparency Spend fork](https://github.com/chris-page-gov/lg-transparency-spend/tree/2bada8b63e5f4abaf8610e3544000bf19118ae0c) | Six selected code/schema/seed files at commit `2bada8b` | [MIT](lgts/2bada8b/LICENSE-MIT) applies to repository code. The fork's categories remain a local analytical classification; inspect any upstream-derived term provenance before declaring equivalence to LGAM. |

CPV main and supplementary term lists, the ISO 4217 currency collection, UN CPC, UNSPSC, GS1 GPC and WCC
transaction rows are **not** copied here. The public
[vocabulary register](../docs/research/vocabulary-register.md) records their
identifiers, source links and gaps. The owner asked for full international
coverage where licensed, with catalogue records and source-linked mappings
where redistribution is unresolved. This snapshot applies that boundary to
term-list families; the ePO modules carry file-level notices and still need a
release obligations check.

The acquired HTML, PHP and SQL are treated as data. The build must never execute
them, follow remote contexts or infer term equivalence from similar labels.

The [official EU eProcurement catalogue](../docs/research/eu-eprocurement-catalogue.md)
adds 75 source-linked dataset records to the register and graph without
copying their terms. Its asset-page hashes are research observations, not a
new acquired source family in this directory. The [rights review](../docs/research/rights-review.md)
records the asset-level questions.

The OCDS `itemClassificationScheme` list contains CPV and CPVS scheme
descriptions citing SIMAP. These are scheme-reference descriptions, not the
CPV term lists. Their attribution and component provenance remain a rights
review point before a reusable release.
