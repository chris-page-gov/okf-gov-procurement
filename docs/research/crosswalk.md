# Candidate procurement crosswalk

**As at 26 December 2026.** This is a small, evidence-bound set of proposed relationships for review. It records scheme-level relationships and candidate interoperability questions; it does not establish term equivalence or authorise importing source terms.

The machine-readable assertions are in [crosswalk.json](crosswalk.json). Each assertion records its direction, relation, status, evidence URLs, scope, source and target versions, and reviewer needed. Inventory references use IDs from [vocabulary-register.json](vocabulary-register.json); field and scheme references are qualified with the inventory ID.

| Assertion | Relationship | Status and boundary |
| --- | --- | --- |
| `CW-CPV-FTS-MAIN` | CPV main vocabulary → UK FTS notice subject matter | The dated release-7 guidance identifies `tender/items/additionalClassifications` and `awards/items/additionalClassifications` for specified notice types, with `scheme=CPV`. Current production schema and UK1 path need verification. This is field use, not term mapping. |
| `CW-CPV-FTS-SUPPLEMENT` | CPV supplementary vocabulary → FTS | Explicitly unmapped: the reviewed release-7 guide did not identify a CPVS field or rule. Check the current production schema before asserting support. |
| `CW-CPV-MAIN-OCDS` | CPV main vocabulary → OCDS `itemClassificationScheme/CPV` | Scheme-level identifier relationship. It does not map individual codes. |
| `CW-CPV-SUPP-OCDS` | CPV supplementary vocabulary → OCDS `itemClassificationScheme/CPVS` | Scheme-level identifier relationship, kept distinct from main CPV. |
| `CW-CPV-EFORMS-SDK` | CPV → eForms SDK `cpv` codelist reference | The pinned SDK metadata identifies `cpv` / `cpv.gc`; this does not establish term-level mappings or blanket rights. |
| `CW-LGTS-BOOKING-GDS-LGAM` | Local `lgts:booking` ↔ GDS LGAM Booking | Reified `closeMatch` candidate only. Not a direct SKOS assertion; compare definitions, hierarchy and provenance. |
| `CW-WCC-CODES-CPV-NEGATIVE-CONTROL` | WCC local payment codes → CPV | Explicitly unmapped. Local account/cost codes must not be inferred as CPV from labels. |
| `CW-EPO-OCDS-LIFECYCLE-UNMAPPED` | ePO lifecycle concepts ↔ OCDS lifecycle model | Unmapped pending concept-level analysis. No specific classes or properties have been equated. |

## Reading the assertions

- `source_ref` points from the source concept or scheme towards the target field or scheme. It does not imply that all source terms have a target counterpart.
- `used-as-classification-in`, `declared-classification-scheme-for` and `referenced-codelist` describe field or scheme use. They are not `exactMatch` claims.
- `closeMatch` is confined to one reified review candidate for the local booking node and GDS page entry. It must not be serialised as a published SKOS triple before review.
- `no-mapping-asserted` is a deliberate negative control. It prevents accounting identifiers from being treated as procurement classifications without evidence.
- CPV main and supplementary lists remain separate. No CPV, FTS, LGAM or WCC term labels have been copied into these files. Rights and version limitations remain attached to the register records and assertions.

## Evidence and review limits

The CPV scheme-level assertions are supported by the register’s CPV source records and the versioned OCDS 1.1.5 `itemClassificationScheme` codelist. The eForms assertion is limited to the `cpv` codelist metadata in SDK 1.16.1. The [official FTS release-7 guide](https://www-tpp.find-tender.service.gov.uk/Notice/Attachment/A-1344#page=34) supports the dated main-CPV field path, while [Procurement Regulations 2024 regulation 14](https://www.legislation.gov.uk/uksi/2024/692/regulation/14) provides the legal subject-matter context. Neither source pins the current production submission schema or proves CPVS support. The LGAM comparison uses the dated 26 December 2026 GDS page snapshot and the fork commit in the register; same wording is not enough to establish a formal mapping. WCC account and cost code semantics remain local and version-unresolved. ePO and OCDS need concept-by-concept review before any lifecycle mapping is proposed.

Required reviewers are named per assertion. In particular, validate live FTS fields and notice rules, ask the LGAM steward and fork maintainer to compare the Booking concepts, and have ePO/OCDS semantic reviewers assess any proposed lifecycle concepts. Until then, candidate links must remain visibly provisional.
