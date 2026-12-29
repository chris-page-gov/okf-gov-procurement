# What can the records tell us?

These are independent examples for Warwickshire County Council (WCC) practitioners. The question numbers refer to the [candidate Gold answers](../gold-questions.json). Each diagram in the offline walkthrough uses the three observations in the corresponding table. The last column locates the evidence. Read the question before opening the facilitator's notes.

## GQ-003 / Counting spend

Finance and procurement · A councillor asks how much the council spent on technology. A colleague has pulled three figures into one spreadsheet.

| Record | Figure | Evidence |
| --- | --- | --- |
| Supplier payments | £400,103.07 | December 2025, account R4506. Twenty positive entries total £404,166.07 and one negative entry is −£4,063.00. Figures exclude VAT. |
| Schools IT notice | £550,000 | Find a Tender 010168-2025. Maximum in the options text. Award status unsuccessful. Published 19 March 2025. |
| Schools software plan | £159,000 | December 2025 pipeline 1261.1. Estimated total for budget planning software, with a proposed start of 1 September 2026. |

Which figure, if any, could you publish as December expenditure? Give it a defensible label. Explain what would go wrong if you added all three.

[WCC payments and scope](https://www.warwickshire.gov.uk/directory-record/8916/payments-to-suppliers-december-2025) · [Schools notice (PDF)](https://www.find-tender.service.gov.uk/Notice/010168-2025/PDF) · [Schools data](https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/010168-2025) · [Pipeline, page 1](https://api.warwickshire.gov.uk/documents/WCCC-910441259-844#page=1)

## GQ-001 / Reading a code

Finance and procurement · A colleague suggests using one finance account to fill in missing Common Procurement Vocabulary (CPV) codes.

| Record | Figure | Evidence |
| --- | --- | --- |
| Payment, row 2247 | £632.50 | Civica UK Ltd, 1 December 2025. Transaction 52251081 in the pound_500 sheet. |
| Account, column D | R4506 | Column E reads IT Support & Maintenance. The row is in Corporate Services. |
| Schools IT notice | 72000000 | Main CPV in WCC - 21303. The release gives the scheme and code. No supplier link between these examples is supplied. |

Would you fill in this CPV for the payment? What records or approvals would change your decision?

[WCC workbook, rows 4 and 2247](https://api.warwickshire.gov.uk/documents/WCCC-428063900-2203) · [Notice, section II.1.2 (PDF)](https://www.find-tender.service.gov.uk/Notice/010168-2025/PDF) · [CPV reference](https://ted.europa.eu/en/simap/cpv)

## GQ-005 / Labelling a payment

Transparency and finance · You are reviewing the column labels for a public spending file in England.

| Record | Figure | Evidence |
| --- | --- | --- |
| WCC workbook | R4505 | Row 12751. Xma Ltd, £749.44 on 22 December 2025. Account description ICT Supplies / Consumables. |
| Code, paragraphs 28–29 | Over £500 | The required fields for individual items of expenditure include merchant category. The WCC publisher describes its own reporting rule as £500 or more per supplier or cost centre. |
| Code, paragraph 58 | SeRCOP | The Service Reporting Code of Practice appears in the section on recommended additional practice for comparing expenditure. |

Can you call column E the national merchant-category list? Explain what the Code asks for, what it recommends and what you would check with the file owner.

[WCC workbook, row 12751](https://api.warwickshire.gov.uk/documents/WCCC-428063900-2203) · [WCC publication rule](https://www.warwickshire.gov.uk/directory-record/8916/payments-to-suppliers-december-2025) · [Transparency Code, 28–30 and 58](https://www.gov.uk/government/publications/local-government-transparency-code-2015/local-government-transparency-code-2015)

## GQ-002 / Checking a notice

Procurement · A reviewer has flagged a missing Common Procurement Vocabulary (CPV) code in the December pipeline. Compare it with a different record for market engagement at Shire Hall.

| Record | Figure | Evidence |
| --- | --- | --- |
| WCC pipeline | 1261.1 | The December 2025 planning table gives the title, dates, pipeline ID and estimated total. It has no CPV column. |
| Find a Tender, UK2 | WCC - 22528 | Preliminary market engagement for workplace booking, 13 May 2025. The item has CPVs 48000000, 72222300 and 72260000. |
| Regulations 2024 | 17 and 14 | Regulation 17(2)(d) covers contract subject matter for this notice type. Regulation 14(1)(f) includes the relevant CPVs so far as known when published. |

Should you flag a missing code as an error in both sources? Identify the publication type and the rule you would use for each.

[Pipeline, page 1](https://api.warwickshire.gov.uk/documents/WCCC-910441259-844#page=1) · [Booking notice (PDF)](https://www.find-tender.service.gov.uk/Notice/020920-2025/PDF) · [Regulation 17](https://www.legislation.gov.uk/uksi/2024/692/regulation/17) · [Regulation 14](https://www.legislation.gov.uk/uksi/2024/692/regulation/14)

## GQ-008 / A search with no results

Supplier and public enquiries · A supplier searches for Common Procurement Vocabulary code 48000000 in two WCC releases. Your search checks only the single classification on the tender.

| Record | Figure | Evidence |
| --- | --- | --- |
| Schools, 19 March | 72000000 | Release 010168-2025. The code appears under tender.classification.id. |
| Booking, 13 May | Field absent | Release 020920-2025. There is no tender.classification.id. Look at the classifications on the first item instead. |
| Booking, item 1 | 3 codes | The additionalClassifications array contains 48000000, 72222300 and 72260000. Both releases are from 2025. |

How many releases match when you check just the tender code? How many match when you include the item codes? Explain to the supplier what a zero tells them about WCC purchases and what the wider search actually found.

[Schools release](https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/010168-2025) · [Booking notice (PDF)](https://www.find-tender.service.gov.uk/Notice/020920-2025/PDF) · [Booking release, tender.items](https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/020920-2025)

## GQ-004 / What does Booking mean?

Architecture and service design · Someone proposes placing the Shire Hall example under Booking in the GDS Local Government Architecture Model (LGAM).

| Record | Figure | Evidence |
| --- | --- | --- |
| WCC market testing | Shire Hall | The notice describes a proposed system for desks and meeting rooms. Its initial test area would have 200 desks and 25 rooms. |
| GDS Local snapshot | Booking | On 26 December 2026 the evolving model described arranging appointments or service slots. The page carries an Open Government Licence v3.0 notice. |
| Spend fork | Booking | Commit 2bada8b has a Booking capability. A separate Room & Resource Booking application type sits under Facilities. |

Would a shared label establish the same scope, owner or licence? Suggest a better description for this case and the evidence needed to approve a mapping.

[Shire Hall notice (PDF)](https://www.find-tender.service.gov.uk/Notice/020920-2025/PDF) · [GDS Local model](https://architecture.cddo.cabinetoffice.gov.uk/gds-local/index.html#capabilities) · [Fork capabilities](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/lgam_classify.php#L21) · [Fork application, line 89](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/db/seed/ct_lgam_app_types.sql#L89)

## GQ-009 / Three routes through the code

Data and digital teams · The Shire Hall title includes the words “Workplace Booking System”. Three routes in the spend fork try to assign a local label to notice text.

| Record | Figure | Evidence |
| --- | --- | --- |
| Fetch | 46 rule keys | Booking includes booking system, appointment system and a pattern for diary management. |
| Import | 34 rule keys | Booking includes the same three patterns. |
| Refresh | 32 rule keys | Booking includes the first two patterns. All three routes use divisions 30, 32, 48, 64, 72 and 73 for selected rules. |

Would the words in this title trigger the Booking pattern on each route? What would that tell you about other notices or the label ultimately stored?

[Fetch, line 103](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/fetch_contracts.php#L103) · [Import, line 172](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/import_fts.php#L172) · [Refresh, line 236](https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/contracts/refresh_fts.php#L236) · [Notice title (PDF)](https://www.find-tender.service.gov.uk/Notice/020920-2025/PDF)

## GQ-006 / Reusing a list

Information governance · The schools IT release records an unsuccessful award. The team wants to publish the status list and the full currency list from the Open Contracting Data Standard (OCDS).

| Record | Figure | Evidence |
| --- | --- | --- |
| Schools award | unsuccessful | The release declares OCDS 1.1. The workshop compares it with a separate snapshot of the 1.1.5 schema lists. |
| Schema snapshot | 18 files | 140 rows imported, including awardStatus.csv. Open Contracting Partnership licenses its schema under Apache 2.0. |
| Currency file | 302 rows | The nineteenth list refers to ISO 4217. The repository records its identity and observed size. |

What would you allow the team to reuse now? Reconcile all 19 files and explain who can authorise reuse of each component.

[Schools release](https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/010168-2025) · [Pinned award list](https://github.com/chris-page-gov/okf-gov-procurement/blob/a610fe2dd24a15e75720ddbc75924d87906dd331/source/ocds/1.1.5/codelists/awardStatus.csv) · [OCDS governance](https://standard.open-contracting.org/latest/en/governance/) · [ISO currencies](https://www.iso.org/iso-4217-currency-codes.html)

## GQ-007 / Comparing releases

Information governance · A developer wants to publish all the code lists in the European eForms software development kit (SDK). They have checked the repository licence.

| Record | Figure | Evidence |
| --- | --- | --- |
| SDK 1.16.1 | 273 lists | The repository carries CC BY 4.0. Its catalogue lists filenames, identifiers and versions. |
| Country in the SDK | 20260923-0 | The catalogue describes country.gc and references ISO 3166. |
| EU Country page | 20261209-0 | The 27 December 2026 capture shows a European Commission reuse notice. |

Which version would a user actually get? Would you approve copying, transforming, indexing and redistributing the full set on this evidence?

[SDK catalogue](https://github.com/OP-TED/eForms-SDK/blob/1ee66d305497d8848b7dd66d205e19e9bb1db958/codelists/codelists.json) · [EU Country asset](https://op.europa.eu/en/web/eu-vocabularies/dataset/-/resource?uri=http://publications.europa.eu/resource/dataset/country) · [Dated catalogue](https://github.com/chris-page-gov/okf-gov-procurement/blob/a610fe2dd24a15e75720ddbc75924d87906dd331/docs/research/eu-eprocurement-catalogue.json)

## GQ-010 / Publishing the vocabulary

Information governance · The team wants to use the booking notice’s Common Procurement Vocabulary (CPV) codes to publish a multilingual list with relationships.

| Record | Figure | Evidence |
| --- | --- | --- |
| Website | CC BY 4.0 | The Publications Office covers EU-owned editorial content and directs readers to individual publication notices. |
| Asset pages | 7 of 75 | Seven pages showed a licence field on 27 December 2026. The main and supplementary CPV pages did not. |
| CPV in two catalogues | 2008 | The SDK and the EU main CPV page show 2008. The WCC notice reports individual codes. |

Can you republish the whole code set? What can you show today and what specific permission or evidence would you seek?

[Copyright notice](https://op.europa.eu/en/web/about-us/legal-notices/publications-office-of-the-european-union-copyright) · [CPV asset](https://op.europa.eu/en/web/eu-vocabularies/dataset/-/resource?uri=http://publications.europa.eu/resource/dataset/cpv) · [EU table index](https://op.europa.eu/en/web/eu-vocabularies/e-procurement/tables) · [Dated catalogue](https://github.com/chris-page-gov/okf-gov-procurement/blob/a610fe2dd24a15e75720ddbc75924d87906dd331/docs/research/eu-eprocurement-catalogue.json)

## Credits and scope

Contains Warwickshire County Council supplier payment data for December 2025, selected, reformatted and aggregated here under [CC BY-SA 2.0 UK](https://creativecommons.org/licenses/by-sa/2.0/uk/). The same licence applies to those adaptations. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), including the two Find a Tender releases. Other sources remain subject to their own terms. Illustrations reconstruct selected fields. No inference of supplier involvement in a notice or official endorsement is intended.
