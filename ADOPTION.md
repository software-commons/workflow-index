# Workflow Index review proposal

The [charter](README.md) defines the scope. This first adoption has no predecessor selection.
Require protection of main, observed SCES validation and Domain fixtures jobs and authenticated
review of gate changes before substantive research. Terms for original material remain open.
This proposal establishes no external facts or product qualification.

## Scientific review

Approved procedures, operating manuals and audit trails covering exception branches are the starting points. Check exact editions and corrections.
Scope predicates to the dimensions in [the manifest](sces/adoption.json).
Documented claims require official documentation. Limit normative claims to governing
text and reported claims to the original study. Derive results from exact qualified
premises. Retain failed and disputed cases and seek independent counterevidence.

Follow the one-step manual path and the multi-actor route. Reverse a handoff, omit a prerequisite, exhaust retries and retain a manual fallback. Keep evidence of completion separate.

## Proposed operations

- [allow-handoff](fixtures/allow-handoff/knowledge.json) — Permit the next actor to take a reviewed exception only after the prerequisite step and within the retry budget. The conflict case disputes `recipient`.
- [fulfil-step](fixtures/fulfil-step/knowledge.json) — The named task accepts its direct operation or an authorized manual alternative when automation is unavailable. The conflict case disputes `task`.
- [timely-receipt](fixtures/timely-receipt/knowledge.json) — Check whether the trace proves timely completion for the same case and recorded trigger tick. The deadline is inclusive. Missing trigger evidence leaves actual timeliness unknown. The conflict case disputes `deadline`.
- [completion-evidenced](fixtures/completion-evidenced/knowledge.json) — Require an execution trace and final receipt for the same run, process revision and target outcome. The receipt cannot precede the last step. A proposal alone leaves actual completion unknown. The conflict case disputes `finalStep`.

The supported state models a premise inside a synthetic fixture only.
Source is SHA-256 of the compact, sorted JSON array containing the records array
and the sole operation definition, without a trailing newline. Recheck each premise
on correction, new edition, dispute, expiry or withdrawal.

## External scope

- Capability (R) for alternative capability requirements.
- Context (C) for role and sector bindings.
- Engineering Practice (C) for a handoff instantiates a review practice.
- Task (R) for steps, outcomes and business objects.

R applies to the named combined output. C applies only when its condition is invoked.
Check the owner, edition, record revision, digest, rights, evidence and applicability
before using a peer. Missing or withdrawn premises withhold the dependent conclusion.

## Records and replay

Allocate opaque lowercase UUIDs without hyphens once. Use registry/entities/SHARD/ID.json
with the first two characters as SHARD. Retain prior IDs and directed changes.
Record leads in registry/candidates/, cutoffs and dispositions in registry/coverage/current.json
and immutable snapshots in registry/coverage/snapshots/. Store domain schemas in schemas/domain/,
plans in research/, SCES revisions in sces/records/ and permitted bytes in sces/artifacts/.

Use SCES at the [protected baseline](https://github.com/software-commons/.github/tree/ab26f278422772f2d9e5d4dd016407d14372a710)
and the [SCIRS standard](https://github.com/software-commons/.github/tree/6f4a00c43d0fa31469294469ce9df0bf785f534f).
Use Python 3.12 with pinned SCES requirements and Commons Engine 1.1.1 at
`a86b40ced8a6c064b47033a14bcfcbd16f16a35f`. With POLICY and STANDARD pointing to those checkouts
and BASE_SHA set to the trusted parent, run these commands in a POSIX shell.

```sh
python -I -B "$POLICY/tools/sces/validate.py" --repo . --base "$BASE_SHA" --repository software-commons/workflow-index
python -B -m unittest discover -s tests -v
for p in fixtures/*/; do
  python -B "$STANDARD/tools/qualification/knowledge.py" "$p" "${p}cases.json" --fixture
done
```

For a real selection freeze the source in an earlier commit, bind the exact report to
the protected knowledge workflow and replace the bootstrap restriction with active
selection verification. Require separate research, independent review and release
authority. Keep prior reports and reader pins available for historical replay.
