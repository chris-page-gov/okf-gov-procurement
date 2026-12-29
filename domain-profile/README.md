# Procurement domain-profile handoff

**Status: draft.** This profile is a research handoff, not an approved domain contract or release decision. It has not been reviewed by a procurement expert. It makes no full-coverage, compliance or official-service claim. The separate source-only prototype requested by the repository owner may be developed on a branch, with all semantic mappings marked candidate until reviewed.

## Scope and source position

The profile is limited to source and standards discovery for UK local government procurement. It distinguishes procurement notices from expenditure records and fixes no live record population: no procurement corpus was acquired or inventoried. Any later record or mapping evaluation must freeze a hashed source snapshot, retain missing and malformed cases, and report denominators and exclusions by source, record family, authority and period. Until then, coverage is discovery-only and unknown.

UK public procurement notices require CPV where the relevant notice rules apply; the exact notice types and regimes need expert confirmation. The Local Government Transparency Code for England requires a merchant category field but does not prescribe a national controlled list. The Code recommends SeRCOP; this handoff does not treat SeRCOP as normative. GDS LGAM is evolving and its page footer states OGL v3.0. OCDS 1.1.5's versioned codelist directory was observed on 26 December 2026 with 19 CSV files and 442 rows. The public candidate imports 18 lists and 140 rows; the 302-row ISO 4217 currency collection is catalogue-only pending rights confirmation. OCDS schema codelists are Apache 2.0 under OCDS governance; externally sourced lists need separate rights care. ePO is pinned at 5.2.0; all 42 Turtle modules have embedded EUPL v1.2 statements, with release obligations still to review. eForms SDK is pinned at 1.16.1 and has mixed rights across artefacts.

Rights for CPV main and supplementary term lists remain unresolved despite public download availability. Rights for CPC, UNSPSC and GPC full terms are also unresolved. The profile therefore permits catalogue identifiers and source links only for those vocabularies; it does not include or authorise full term lists. Public LinkedIn comments are recorded only as qualitative signals, not representative requirements or normative evidence.

## Mapping and evaluation policy

Keep source-native schemes, codes, versions and record families distinct. A future crosswalk must be a qualified assertion with both scheme versions, relation, evidence, reviewer, status and uncertainty. Do not infer equivalence from matching labels, code strings or model similarity, and do not hide missing, conflicting or rights-blocked cases.

Evaluation is planned in two stages. First, validate a tiny fixture containing an ordinary notice, missing classification, conflicting classification, unsafe URL and digest mismatch. Then freeze those same bytes and run the selected actual consumer through search, filters, evidence links and deep-link reload. Hold out records and code families by source and time where feasible. Report precision, recall, coverage and unresolved/conflicting counts with explicit denominators. No corpus, held-out set, consumer lock or expert-reviewed mapping is available yet.

## Open decisions and next gate

Before a semantic release, assign a named domain owner and relevant procurement expert, confirm the notice applicability boundary, resolve rights per source/version/operation, select a bounded source snapshot and set held-out evaluation thresholds before examining results. The initial defaults are to keep restricted full terms out, preserve native classifications, and make no coverage claim. Public source-repository status does not approve a semantic bundle or release.

## Validation

The profile is expressed in equivalent YAML and JSON. The OKF Explorer v2 schema and reference checker passed both files together:

```text
uv run --locked python scripts/check_domain_profile.py \
  ../okf-gov-procurement/domain-profile/domain-profile.yaml \
  --equivalent ../okf-gov-procurement/domain-profile/domain-profile.json \
  --repository-root ../okf-gov-procurement
```

Run from an `okf-explorer` checkout at `e106cefedb8568c709c1de840ef7a08a34f8abb7`, with the repositories as siblings. Result on 27 December 2026: `domain profile validation passed`; canonical SHA-256 `faf8eb5a9996b4c6132d1ed60e813bda03c330208888127f77daa1b0b0ca22bc`. This verifies schema, declared cross-references, profile consistency and JSON/YAML equivalence. It does not independently verify the cited source contents, rights, procurement interpretation, corpus coverage, actual-consumer journeys or expert approval.
