# Procurement evaluation questions

[Gold questions](gold-questions.json) records seven candidate user personas and eight question-and-answer cases for a future procurement discovery graph. The cases focus on source boundaries, evidence and prohibited inferences, including local WCC payment codes versus CPV, GDS LGAM versus local models, merchant categories versus recommended SeRCOP, and OCDS and eForms reuse rights.

These are research fixtures, not expert-validated answers or evidence that a graph currently supports the journeys. The source links identify where a reviewer should verify each answer. Full CPV, CPC, UNSPSC and GPC vocabulary terms remain outside scope while rights are unresolved. OCDS and eForms statements are scoped to the named version and artefact; a directory or repository-level licence must not be treated as blanket permission for third-party terms.

The [illustrated walkthrough](walkthrough.md) follows three decisions from source to answer, with pinned GitHub links and explicit negative controls. Run `uv run --locked python scripts/evaluate_gold.py --check` to verify the [deterministic report](../../bundle/evaluation.json). Four of eight questions have machine-checkable graph safeguards; the other four require human review. A passing machine check does not validate a Gold answer's policy interpretation or usefulness.

For any later evaluation, freeze the records, source versions and denominator before testing. A correct answer must expose uncertainty and source provenance, and must not infer equivalence, legal applicability or absence from a code resemblance or missing record.
