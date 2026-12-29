# Walk through five decisions

For a facilitated review of all ten Gold answers, use the [Warwickshire practitioner workshop](workshop/README.md).

This illustrated walkthrough uses the [candidate Gold questions](gold-questions.json)
to show how a reviewer should challenge the graph. It is a research exercise,
not evidence that WCC has adopted the profile or that users have completed a
task successfully. Each answer points to a source or an explicit gap.

## 1. A payment code is not a procurement classification

**Persona:** WCC spending data analyst. **Story:** I want to compare published
supplier payments with procurement notices without presenting a misleading
technology-spend total. **Gold question:** [GQ-001](gold-questions.json),
“Does a WCC payment code correspond to a CPV code just because their numbers look alike?”

```mermaid
flowchart LR
    P[WCC payment row] --> A[Local account and cost codes]
    N[Procurement notice] --> C[CPV subject code]
    A -. no evidenced mapping .-> C
    A --> R[Retain the local code and provenance]
    C --> R
```

**Gold answer:** The code string alone cannot establish a CPV mapping. The
graph's [negative-control assertion](../research/crosswalk.md) keeps the
fields separate. Check the actual WCC file, its period and code definitions,
then seek a finance-owner-approved mapping if one is needed. The
[WCC payment directory](https://www.warwickshire.gov.uk/directory/42/warwickshire-open-data/category/290)
and [December 2025 pipeline](https://api.warwickshire.gov.uk/documents/WCCC-910441259-844)
are separate publication surfaces. Phil's [pinned fork taxonomy source](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/lgam_classify.php)
is an analytical model, not a WCC code dictionary.

**Code check:** `scripts/check_graph.py` requires the WCC-to-CPV negative
control and rejects direct `skos:closeMatch`, `skos:exactMatch` or `owl:sameAs`
assertions. A person still has to decide whether a future mapping is valid.

## 2. Similar capability labels invite a review

**Persona:** WCC technology architect. **Story:** I want to compare a local
application inventory with GDS Local's emerging architecture model and keep
its lineage clear. **Gold question:** [GQ-004](gold-questions.json), “Is this
Warwickshire local government data model the GDS LGAM model?”

```mermaid
flowchart LR
    L[Local fork: 7 layers, 70 nodes, 100 app types]
    G[GDS LGAM snapshot: 9 layers, 5 subdomains, 86 terms]
    L --> M[Booking label comparison]
    G --> M
    M --> Q[Candidate close match; definitions and hierarchy to review]
```

**Gold answer:** No identity or blanket equivalence has been established.
The local code at [commit `2bada8b`](https://github.com/chris-page-gov/lg-transparency-spend/tree/2bada8b63e5f4abaf8610e3544000bf19118ae0c/db/seed)
and the [dated GDS page](https://architecture.cddo.cabinetoffice.gov.uk/gds-local/index.html)
have different structures. The [crosswalk](../research/crosswalk.md) records
one Booking comparison as a reified candidate. Review definitions, placement,
source lineage and intended use with the relevant stewards before promotion.

**Code check:** The static extractors read the pinned HTML, PHP and SQL as
data, verify the observed denominators and preserve separate scheme IRIs.

## 3. An open directory can contain restricted components

**Persona:** information governance and rights reviewer. **Story:** I want to
reuse international vocabulary material in a public prototype and know which
components require permission. **Gold questions:** [GQ-006 and GQ-007](gold-questions.json).

```mermaid
flowchart TD
    O[OCDS 1.1.5: 19 list identities] --> A[18 admitted CSVs: 140 rows]
    O --> X[Currency: 302 observed rows, metadata only]
    E[eForms SDK 1.16.1] --> Y[273 list metadata records]
    E --> Z[Component term files excluded]
    X --> R[Confirm ISO 4217 collection rights]
    Z --> R2[Review each component licence]
```

**Gold answer:** A repository or directory licence does not automatically
clear every third-party collection. The [OCDS versioned directory](https://standard.open-contracting.org/schema/1__1__5/codelists/)
was observed with 19 files and 442 rows. The public candidate excludes the
ISO 4217 currency collection while retaining its identity and count; see
[ISO's licence terms](https://www.iso.org/terms-conditions-licence-agreement.html).
The [pinned eForms catalogue](https://github.com/OP-TED/eForms-SDK/blob/1ee66d305497d8848b7dd66d205e19e9bb1db958/codelists/codelists.json)
contributes list metadata, with no `.gc` term files. Read the
[licensing decisions](../../LICENSE_DECISIONS.md) before importing more.

**Code check:** The source manifest check rejects a currency CSV or eForms
term file in the snapshot. The graph check requires metadata-only status and
zero currency and eForms term nodes.

## 4. Test whether the fork's classifiers agree

**Persona:** WCC data steward. **Story:** I need to know whether the same
notice can receive comparable labels after different import and refresh
paths. **Gold question:** [GQ-009](gold-questions.json), “Do the three fork FTS
paths use the same LGAM classifier?”

```mermaid
flowchart LR
    N[One fixed notice fixture] --> F[Fetch: 46 rule keys]
    N --> I[Import: 34 rule keys]
    N --> R[Refresh: 32 rule keys]
    F --> C[Compare outputs and first matches]
    I --> C
    R --> C
```

**Gold answer:** The pinned tables differ, even though all three use the same
six CPV divisions as a gate. The [static audit](../research/fork-code-audit.md)
checks their source hashes and structure without executing PHP. It does not
show how a particular notice will be labelled. Use a permitted, frozen notice
fixture to test all three paths before drawing an operational conclusion.

## 5. Check the licence of the asset, not only the website

**Persona:** information governance and rights reviewer. **Story:** I need to
decide whether an EU vocabulary can be included in a public crosswalk.
**Gold question:** [GQ-010](gold-questions.json), “Does the Publications Office
website CC BY notice let us copy every CPV and EU eProcurement term?”

```mermaid
flowchart LR
    W[Website editorial CC BY notice] --> Q[Check the individual asset]
    A[75 official eProcurement asset pages] --> Q
    Q --> L[7 display a licence field]
    Q --> U[68 have no displayed licence]
    L --> R[Check component and intended reuse]
    U --> R2[Ask rights owner; catalogue only]
    S[eForms SDK IDs] --> M[68 shared IDs: 56 same versions, 12 different]
    M --> R3[Metadata relationship only]
```

**Gold answer:** The [Publications Office copyright notice](https://op.europa.eu/en/web/about-us/legal-notices/publications-office-of-the-european-union-copyright)
licences EU-owned editorial website material and directs CELLAR and EU
Vocabularies reuse questions to its rights team. The [official table index](https://op.europa.eu/en/web/eu-vocabularies/e-procurement/tables)
and our [dated asset catalogue](../research/eu-eprocurement-catalogue.md)
show where each list came from, what version its page displayed and whether
the page displayed a licence. The [rights review](../research/rights-review.md)
records the component questions. A shared SDK identifier or displayed licence
does not itself establish term equivalence or cover an unexamined third-party
component.

**Code check:** `scripts/audit_eu_vocab.py` reconciles every official asset
URI with the register. `scripts/evaluate_gold.py` requires all 75 to remain
catalogue-only, checks the seven displayed licence fields and rejects an
ePO licence claim unless each of the 42 pinned Turtle modules carries its
file-level EUPL v1.2 statement.

## Evaluate with people

The machine checks establish bounded structure and prohibited assertions.
Ask finance, procurement, architecture, data and rights reviewers to answer
the Gold questions independently using the linked source material. Record
correctness, source traceability, uncertainty, time taken and disagreements.
Compare the graph view with a simple table view before deciding whether the
extra graph structure helps their actual work.
