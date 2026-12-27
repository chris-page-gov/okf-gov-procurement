# Candidate procurement vocabulary register

**As of:** 27 December 2026
**Branch:** `research/procurement-domain-profile`
**Machine register:** [vocabulary-register.json](vocabulary-register.json)

This is a source inventory for domain review. It records candidate schemes, fields, legal schedules, data standards, sources and portals with their known release identifiers, intended role, rights position, import state and next evidence check. It does not claim exhaustive coverage or assert equivalence. The companion graph imports only bounded, licensed source families and marks other records as partial, metadata-only or unimported.

## Reading the register

`applicability` separates normative instruments, source-native lists, projections used to publish data, and reference-only systems. The distinction is about a candidate role in this research, not a claim that every record is an official controlled vocabulary. Version strings preserve uncertainty: `unknown`, `not stated`, and `not pinned` mean the exact release must be found before extraction. A portal mention does not establish that an API, export, schema or codelist exists.

The source URLs point to official or primary publisher pages where identified. The rights field is deliberately conservative: public access, a repository code licence, or a legal instrument does not by itself establish permission to copy and redistribute a separate term list. The [OCDS governance statement](https://standard.open-contracting.org/latest/en/governance/) identifies Apache 2.0 for its schema. The [GDS LGAM footer](https://architecture.cddo.cabinetoffice.gov.uk/gds-local/index.html) states Open Government Licence v3.0, and the pinned [ePO 5.2.0 repository](https://github.com/OP-TED/ePO/tree/v5.2.0) carries EUPL 1.2. Asset-specific or third-party rights still need attention. SeRCOP is a commercial CIPFA publication; this register does not reproduce its content. The EU Publications Office [asks reusers to check CELLAR and EU Vocabularies conditions](https://op.europa.eu/en/web/about-us/legal-notices/publications-office-of-the-european-union-copyright), so CPV terms remain excluded pending confirmation.

## Candidate coverage

The 52 records include:

- CPV main and supplementary vocabularies, both identified as the 2008 edition;
- UK Find a Tender Service notice enums, with the current package still to pin, and OCDS 1.1.5 codelists;
- the Local Government Transparency Code merchant-category field, for which the Code does not define a single national list, and CIPFA SeRCOP 2026/27;
- GDS Local LGAM, plus separate project-owned LGAM-related, application-type and technology-spend category records;
- EU ePO 5.2.0, eForms SDK 1.16.1 and OC4IDS 0.9.5;
- UN CPC 2.1, NAICS 2022, UNSPSC and GS1 GPC;
- Canada’s GSIN; historical Russian OKDP and OKPD; Mexico’s CUCOP; US PSC; the customs HS classification; UN/CEFACT Recommendation 20, QUDT and ISO 4217, all recorded as external references from OCDS rather than UK adoption claims;
- UK local-government ProClass, plus international ECLASS, ETIM, COFOG and NIGP. ProClass is discussed in [LGA 2025 transparency guidance](https://www.local.gov.uk/sites/default/files/documents/Updated%20guidance%202025%20-%20publishing%20spending%20and%20procurement%20information%20-%20final%20for%20publishing.pdf); none is asserted to be used by WCC. COFOG classifies government functions rather than procured products;
- LGA publication schema guidance and its separately described ProClass-to-CPV mapping resource, the historical Cabinet Office Common Areas of Spend procurement definition, WCC's In-Tend supplier-alert classification field and a WCC-hosted historical ProClass C17.1 reference. The historical WCC document does not establish current adoption;
- six named EU eProcurement authority lists, the OCDS bids extension, UBL 2.3, OpenPeppol eDelivery code lists and the OCDS-for-eForms profile, all retained as catalogue-only pending exact component/version/rights checks;
- WTO GPA 2012 coverage schedules, Scotland PCS/OCDS, Sell2Wales and eTendersNI;
- WCC's local supplier-payment code fields and its December 2025 pipeline, recorded as source surfaces rather than national code lists.

The `fork-*` records point at the reviewed `lg-transparency-spend` commit `2bada8b63e5f4abaf8610e3544000bf19118ae0c`. They flag local project structures for source tracing; they do not assert that all project category fields or seed tables were exhaustively enumerated. In particular, local database fields may be free text rather than controlled lists.

## Reconciliation

The JSON declares 52 records and 52 unique IDs. Import states are 46 `none`, 1 `partial`, 4 `full` and 1 `metadata-only`. Applicability counts are 1 normative, 12 source-native, 2 projection and 37 reference-only. Seventeen records have an explicit unresolved release/version flag under the register's text rule; the count is a triage signal. Five records have a clear top-level reuse licence with attribution or notice conditions; 47 still need source-specific rights work. A cleared source-family licence is not permission to copy every externally sourced term it references. In particular, the 302-row ISO 4217 currency collection is excluded; the graph retains its catalogue record and observed count.

For each further import, verify the exact authoritative release and asset, preserve source-native identifiers and language, record licence evidence and retrieval date, then review the relevance to the target procurement/spend question. The [candidate crosswalk](crosswalk.md) records direction, scope, evidence and outstanding review. It does not publish direct SKOS equivalence triples.

## Sources and verification

The JSON provides a primary source URL, version statement, reason and next check for each record. Current FTS enums and Welsh and Northern Irish portal schemas remain unpinned. The February 2022 PCS publication-policy document is labelled v1.3; that must not be mistaken for an OCDS standard version. GDS LGAM describes a work in progress, so a dated snapshot is needed for term extraction. The official eForms SDK 1.16.1 tag has been checked, and its catalogue declares 273 codelists; rights for each component term list remain to be reviewed.

The graph and source checks report the admitted term and metadata counts separately. The [coverage matrix](crosswalk-coverage.md) accounts for each registered candidate, including unmapped and rights-blocked cases. The register denominator is a dated research boundary, not a census of every international procurement vocabulary.
