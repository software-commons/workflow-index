# Workflow Index

Workflow Index is intended to represent how work gets done and which combinations of abilities can achieve it. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

This repository is in preparation for development. The descriptions and examples below describe intended scope; they do not assert that a dataset, implementation, research result, qualification process, or release exists.

## Purpose

Represent how work gets done and which combinations of abilities can achieve it. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown. Software Commons can reuse that reference across domains; engineers can use it to make decisions without conflating different meanings or contexts.

## Information coverage

The intended inventory includes: Ordered and concurrent steps, actors, handoffs, triggers, timers, branches, retries, controls, evidence of completion, manual fallbacks, alternative paths and task-to-capability rules. Include a one-step workflow for an isolated task. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes approved process descriptions, audit trails, operational studies and documented task requirements.

## Examples

These are illustrative modeling examples, not qualified research findings:

- A reconciliation workflow can route a matched invoice to approval and a disputed invoice to manual review.
- An automated path that skips a required approval fails the workflow even if the routine matching step succeeds.

## Scope and ownership boundaries

No products or preferred vendor. Distinguish observed practice from a proposed redesign. Atlas evaluates feasible combinations and the option of removing redundant steps. References to entities governed elsewhere should identify the owner and immutable release or revision; they do not transfer authority. Distinguish an external source citation from a cross-index data dependency.

## Dependencies

Required inputs apply to the named cross-index output at the proposed scope, not to all independent research. Conditional inputs become necessary for the specific assertion or question that activates them. An external source can be consulted without requiring a Commons release.

### Required upstream data

- [task-index](https://github.com/software-commons/task-index) — steps, outcomes and business objects.
- [capability-index](https://github.com/software-commons/capability-index) — alternative capability requirements.

### Conditional upstream data

- [context-index](https://github.com/software-commons/context-index) — role and sector bindings.

### Independent external evidence

Approved process descriptions, audit trails, operational studies and documented task requirements.

### Direct downstream consumers

- [workload-index](https://github.com/software-commons/workload-index) — branch frequencies and repeated steps.
- [observation-index](https://github.com/software-commons/observation-index) — observed process and outcomes.
- [software-atlas](https://github.com/software-commons/software-atlas) — alternative processes.

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. This charter does not claim those controls have already been implemented or passed.

## Relationship to Software Atlas

[Software Atlas](https://github.com/software-commons/software-atlas) is intended to use independently versioned knowledge to compare existing alternatives and evaluate opportunities for improvement. For example, a reconciliation workflow can route a matched invoice to approval and a disputed invoice to manual review. Atlas would combine the applicable evidence with a user's requirements and scenario, retaining uncertainty rather than treating this example as a finding.

## Related repositories

- [task-index](https://github.com/software-commons/task-index) — Identify the human outcome that must be achieved, independently of the current tool.
- [capability-index](https://github.com/software-commons/capability-index) — Define what a solution must be able to do in terms that demand and supply can share.
- [context-index](https://github.com/software-commons/context-index) — Describe who does the work and where evidence applies.
- [workload-index](https://github.com/software-commons/workload-index) — Specify how much work, of what mix, must be handled under which conditions.
- [Software Commons governance](https://github.com/software-commons/.github) — shared mission, policies and standards.
