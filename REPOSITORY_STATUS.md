# Repository status

- Public experiment on `research/procurement-domain-profile`.
- Default branch `main` starts at `3ee5d57e9aa93ebfce2cd4e5ef333a027008acc3`.
- Five hash-checked source families support offline graph generation.
- 123 records, 75 candidate assertions and 33 glossary concepts.
  The graph excludes EU authority-list terms and WCC transactions.
- `bundle/manifest.json` binds candidate output bytes.
- Producer CI and semantic release remain disabled.
- [Practitioner exercise](https://chris-page-gov.github.io/okf-gov-procurement/) and question booklet deployed from
  [gh-pages at e2db77b](https://github.com/chris-page-gov/okf-gov-procurement/commit/e2db77b34ac36f6cf7842795a6bc8f613911e88c).
  WCC feedback goes to Microsoft Forms.
- Owner, procurement, vocabulary and WCC data reviews remain open.

## BOOT-01 — Review the producer foundations

The Explorer bootstrap at `e106cefedb8568c709c1de840ef7a08a34f8abb7`
supplied the foundations. Close this after domain, rights and consumer review
against an exact commit. The semantic contract remains in migration.

## RESEARCH-01 — Validate the candidate with practitioners

Ask WCC finance, procurement and technology owners, Phil Rumens and GDS Local
to review the [Gold questions](docs/evaluation/README.md),
`docs/research/crosswalk.md` and `docs/research/assessment.md`.
Test all ten proposals at `a610fe2`, local codes and LGAM lineage.
Record the revision, disagreements, corrections and owner decisions before closure.

## RIGHTS-01 — Confirm component permissions

ISO 4217, CPV and eForms component terms remain excluded. Confirm their asset
rights before import. The 42 ePO Turtle modules have explicit EUPL v1.2
statements. Review obligations and exceptions before semantic release.
See the [licensing decisions](LICENSE_DECISIONS.md) and
[rights review](docs/research/rights-review.md).

## RIGHTS-02 — Clarify EU vocabulary asset terms

Of 75 assets in `docs/research/eu-eprocurement-catalogue.md`, seven pages
displayed a licence field and 68 did not. The project lead is handling the
CPV and supplementary CPV enquiry separately.
Record any decision from the rights owner before import.

## VOCAB-01 — Test the expanded crosswalk and glossary

Review the 68 EU-to-eForms shared identifiers: 56 versions match and 12 differ.
Test `docs/research/glossary.md` with WCC practitioners. Require
source rights and a review decision before adding term mappings.

## CODE-01 — Test classifier parity in the fork

The [static audit](docs/research/fork-code-audit.md) found different LGAM
rule tables in three FTS paths. The workshop checks individual Booking patterns.
Run a fixed permitted notice through all three before inferring production impact.
