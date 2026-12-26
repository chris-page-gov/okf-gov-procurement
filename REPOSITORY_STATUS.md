# Repository status

- Lifecycle: public source repository with experimental candidate work on
  `research/procurement-domain-profile`
- Default branch: `main`, initial bootstrap commit `3ee5d57e9aa93ebfce2cd4e5ef333a027008acc3`
- Source acquisition: bounded to five pinned, hash-checked families; no
  network fetch in graph generation
- Graph generation: candidate only; `bundle/manifest.json` binds output bytes
- CI, semantic publication and deployment: disabled
- Owner, procurement, vocabulary and WCC data reviews: outstanding

## BOOT-01 — Review the producer foundations

The Explorer bootstrap at `e106cefedb8568c709c1de840ef7a08a34f8abb7`
supplied the foundations. The initial bootstrap and tracking checks passed.
The semantic contract still declares migration and no semantic publication.
Close BOOT-01 only when the procurement domain profile, rights and consumer
checks are reviewed against an exact commit.

## RESEARCH-01 — Validate the candidate with practitioners

Ask WCC finance, procurement and technology owners, Phil Rumens and relevant
GDS Local/standards stewards to review the [Gold questions](docs/evaluation/README.md),
the [crosswalk](docs/research/crosswalk.md) and the need assessment in
`docs/research/assessment.md`.
Pin current FTS schema fields; check the GDS/local Booking lineage and the
meaning of WCC's local codes. Record disagreements and unmapped cases.

## RIGHTS-01 — Confirm component permissions

The ISO 4217 currency collection, CPV terms, eForms component lists and other
unlicensed external sets remain catalogue-only. Confirm rights, attribution,
versions and assets before importing their full term lists. The
[licensing decisions](LICENSE_DECISIONS.md) describe the current boundary.
