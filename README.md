# UK government procurement vocabulary

This public repository tests whether source-linked language can help councils
connect procurement notices, contracts, technology capabilities and published
spending without confusing their different purposes. It is an experimental
OKF+ producer and research pack, not an official GDS Local, WCC or procurement
standard.

[Try the Warwickshire practitioner walkthrough](https://chris-page-gov.github.io/okf-gov-procurement/) on GitHub Pages.
Cases 1 and 5 take about 20 minutes together. WCC colleagues can review both
and submit their verdicts once in Microsoft Forms. The public site collects
no answers.

The default branch contains the disabled producer bootstrap. This research
branch contains a candidate graph and evaluation fixtures for review. Producer
CI and semantic release remain disabled. Only the participant exercise and
question booklet are on Pages. The [repository status](REPOSITORY_STATUS.md)
records the next decisions.

## Start here

- [Need assessment](docs/research/assessment.md): UK policy, international work,
  WCC relevance and evidence limits, including the observed LinkedIn discussion.
- [Vocabulary register](docs/research/vocabulary-register.md): 123 candidate
  records, including all 75 assets in the dated official
  [EU eProcurement catalogue](docs/research/eu-eprocurement-catalogue.md).
  It is a defined research boundary, not a census of every international code set.
- [Source and rights boundary](source/README.md): 128 pinned source files from
  five families. It records excluded terms and the ePO file-level EUPL notices.
- [Candidate crosswalk](docs/research/crosswalk.md): 75 qualified assertions,
  with a [coverage matrix](docs/research/crosswalk-coverage.md) for every
  registered candidate and an explicit warning against inferring CPV from
  WCC accounting codes.
- [Graph index](bundle/index.md): a byte-bound N-Quads candidate.
  All mappings remain review candidates; no direct SKOS match is published.
- [Working glossary](docs/research/glossary.md) and [rights review](docs/research/rights-review.md):
  original definitions, asset-specific evidence and questions to resolve before
  publishing additional terms.
- [Personas and Gold questions](docs/evaluation/README.md): research fixtures
  for testing decisions and prohibited inferences, with an
  [illustrated walkthrough](docs/evaluation/walkthrough.md) and
  [machine report](bundle/evaluation.json). The [WCC practitioner workshop](docs/evaluation/workshop/README.md)
  tests all ten proposals against public evidence. No practitioner verdicts are recorded.
- [Static fork code audit](docs/research/fork-code-audit.md): compares three
  pinned FTS classification paths and records their differing rule tables.
- [Domain profile](domain-profile/README.md): draft adoption and release
  questions, with no owner or expert approval recorded.

## Reproduce the candidate

The project pins Python dependencies in `uv.lock` and requires uv 0.13.4.
From the repository root, run:

```sh
uv run --locked python scripts/check_source_manifest.py
uv run --locked python scripts/audit_eu_vocab.py
uv run --locked python scripts/reconcile_eu_research.py
uv run --locked python scripts/render_research_docs.py
uv run --locked python scripts/build_graph.py --check
uv run --locked python scripts/check_graph.py
uv run --locked python scripts/audit_fork_classifiers.py --check
uv run --locked python scripts/evaluate_gold.py --check
```

`scripts/build_graph.py --write` rebuilds `bundle/` from the pinned local
snapshot. It does not fetch sources, execute the acquired PHP or HTML, or
follow remote RDF imports. The generated files must be reviewed together with
the source manifest and [licensing decisions](LICENSE_DECISIONS.md).

## Standards and provenance

This producer targets OKF core 0.3 and the Bundle Wiki v2 semantic profile.
The semantic contract remains in migration until consumer and owner checks
pass. Use the [central standards register](https://github.com/chris-page-gov/okf-explorer/blob/main/docs/okf-standards.md),
its [machine register](https://raw.githubusercontent.com/chris-page-gov/okf-explorer/main/registry/okf-standards.json)
and the version-specific bundle catalogue links they provide. The producer
foundation came from [OKF Explorer at `e106cef`](https://github.com/chris-page-gov/okf-explorer/tree/e106cefedb8568c709c1de840ef7a08a34f8abb7).
A catalogue entry or passing source check does not certify conformance.
