# Procurement evaluation questions

[Gold questions](gold-questions.json) records seven candidate user personas and nine question-and-answer cases for a future procurement discovery graph. The cases focus on source boundaries, evidence and prohibited inferences, including local WCC payment codes versus CPV, GDS LGAM versus local models, merchant categories versus recommended SeRCOP, OCDS and eForms reuse rights, and classifier parity in the fork.

These are research fixtures, not expert-validated answers or evidence that a graph currently supports the journeys. The source links identify where a reviewer should verify each answer. Full CPV, CPC, UNSPSC and GPC vocabulary terms remain outside scope while rights are unresolved. OCDS and eForms statements are scoped to the named version and artefact; a directory or repository-level licence must not be treated as blanket permission for third-party terms.

The [illustrated walkthrough](walkthrough.md) follows four decisions from source to answer, with pinned GitHub links and explicit negative controls. Run `uv run --locked python scripts/evaluate_gold.py --check` to verify the [deterministic report](../../bundle/evaluation.json). Five of nine questions have machine-checkable graph or code safeguards; the other four require human review. A passing machine check does not validate a Gold answer's policy interpretation or usefulness. The [fork code audit](../research/fork-code-audit.md) documents the ninth question's static evidence and the fixture test still needed.

For any later evaluation, freeze the records, source versions and denominator before testing. A correct answer must expose uncertainty and source provenance, and must not infer equivalence, legal applicability or absence from a code resemblance or missing record.
