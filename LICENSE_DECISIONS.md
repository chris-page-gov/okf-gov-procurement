# Licensing decisions

No repository-wide licence is inferred. Record separately:

- the licence for repository-authored code and documentation;
- the rights basis for every acquired source family;
- redistribution constraints for snapshots and generated projections; and
- the reviewer and evidence for each decision.

The copied producer tracking script and its lock file come from
[`okf-explorer` at `e106cef`](https://github.com/chris-page-gov/okf-explorer/tree/e106cefedb8568c709c1de840ef7a08a34f8abb7)
and retain that repository's MIT code licence, reproduced in
[`LICENSE-CODE.md`](LICENSE-CODE.md). No licence has yet been granted for new
repository documentation or procurement source material. Public visibility
does not itself grant redistribution rights.

## Candidate branch source decisions

The [source manifest](source/manifest.json) pins the files, digests, source URLs
and family-level notices. The [source README](source/README.md) explains each
admitted family. This is a research rights decision, not legal approval for a
semantic release.

| Component | Current treatment | Evidence and condition |
| --- | --- | --- |
| OCDS 1.1.5 | 18 codelist CSVs and 140 rows admitted under the publisher's Apache 2.0 schema/codelist statement | [OCDS governance](https://standard.open-contracting.org/latest/en/governance/); preserve attribution. The CPV/CPVS scheme descriptions cite SIMAP and need component provenance review before a reusable release. They are not full CPV terms. |
| ISO 4217 currency list within OCDS | Catalogue metadata only; 302 observed source rows excluded | [OCDS codelist documentation](https://standard.open-contracting.org/latest/en/schema/codelists/), [ISO currency page](https://www.iso.org/iso-4217-currency-codes.html) and [ISO licence terms](https://www.iso.org/terms-conditions-licence-agreement.html) do not jointly establish permission to republish the whole collection. |
| eForms SDK 1.16.1 | 273 list metadata entries only; no `.gc` component lists | SDK root CC BY 4.0; review each component's source and rights before importing terms. |
| ePO 5.2.0 | The 42 pinned Turtle modules each carry an embedded EUPL v1.2 statement; their named graphs record that file-level licence. EUPL obligations and any stated exceptions still need release review. | The [upstream README](https://github.com/OP-TED/ePO/blob/v5.2.0/README.md#licence) assigns CC BY 4.0 to documents and EUPL 1.2 to code/scripts. The [core Turtle file](https://github.com/OP-TED/ePO/blob/2276eb5638bac5f66c80ec133bc6a24d0fdd5b76/implementation/ePO_core/owl_ontology/ePO_core.ttl) illustrates the statement checked in every module; the root [EUPL notice](source/epo/5.2.0/LICENSE-EUPL-1.2) is retained. This is not a repository-wide graph licence. |
| GDS Local LGAM | Dated page snapshot and 100 extracted concepts under OGL v3.0 | [Page footer](https://architecture.cddo.cabinetoffice.gov.uk/gds-local/index.html); model is evolving. |
| LG Transparency Spend fork | Six pinned source/schema/seed files and 177 extracted local concepts under MIT | [MIT notice](source/lgts/2bada8b/LICENSE-MIT); source lineage and equivalence still need review. |
| CPV, CPC, UNSPSC, GPC and further external lists | Catalogue-only pending component rights and exact release | The [rights review](docs/research/rights-review.md) separates the Publications Office website, EU Vocabularies assets, UNDP site terms and other source families. The [EU catalogue](docs/research/eu-eprocurement-catalogue.md) records all 75 observed eProcurement assets without their terms. |

No repository-wide licence is asserted for newly authored research prose or
the mixed-source graph. A reviewer must settle appropriate permissions and
notices before a reusable release.
