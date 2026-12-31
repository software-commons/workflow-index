# Workflow Index

Workflow Index is intended to represent how work gets done and which combinations of abilities can achieve it. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

The [adopted review process](ADOPTION.md) includes executable, synthetic examples for allow-handoff, fulfil-step, timely-receipt, completion-evidenced. The charter below describes intended coverage. Scientific review, qualification and distribution remain open.

[Run the offline walkthrough](examples/README.md) to compare manual fallback, exception handoffs, retry limits and receipt evidence. Each example shows which inputs changed and how to inspect the Engine trace.

[Compare invoice routes](examples/invoice.md) with a pinned Task candidate
and a Capability fixture. See how import acceptance, method eligibility,
cancellation and observed completion can differ on one hypothetical attempt.

[Explore the draft handoff study](research/README.md) to compare a first
attempt, an interruption after branch creation and a retry with an open
draft. The study models one pinned adoption procedure with hypothetical
inputs. It cannot establish that a draft exists or authorize a change.

## Purpose

Represent how work gets done and which combinations of abilities can achieve it. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown.

## Information coverage

The intended inventory includes: Ordered and concurrent steps, actors, handoffs, triggers, timers, branches, retries, controls, evidence of completion, manual fallbacks, alternative paths and task-to-capability rules. Include a one-step workflow for an isolated task. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes approved process descriptions, audit trails, operational studies and documented task requirements.

## Examples

These are illustrative modeling examples, not qualified research findings:

- A reconciliation workflow can route a matched invoice to approval and a disputed invoice to manual review.
- An automated path that skips a required approval fails the workflow even if the routine matching step succeeds.

## Scope limits

Distinguish observed practice from proposed redesign. Exclude product preferences and scenario rankings.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. Verify the protected checks against each candidate before relying on them.

## License and attribution

For authorized original contributions, [Apache-2.0](LICENSE) covers code and tests. [CC BY 4.0](LICENSE-DATA) covers data and documentation. Credit Software Commons Workflow Index contributors and retain individual credits. See [NOTICE](NOTICE) for attribution, exclusions and upstream terms. Existing grants and specific notices remain in effect.
