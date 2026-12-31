# What if a draft submission was interrupted?

Consider a plan to update a consumer's policy pins. The job sent a request
to create a branch, then lost the response. Should the next attempt create
another branch? Start with `lost-ref-response`. Now compare `resume`, where
a matching branch is visible, with `collision`, where its tree differs.
A lost response alone cannot distinguish these situations.

**Provisional study WI-DRAFT-01, model 0.1.0.** The process comes from a
single [organization revision][org]. All observations are hypothetical.
This standalone research model does no Git, network or account operations.
It provides no receipt, approval, eligibility to act or proof of completion.

## Run from the Workflow Index root

Python 3.12 and the standard library suffice. Each command is independent.

```sh
python -ISB research/handoff.py
python -ISB research/handoff.py --case resume --json
python -ISB research/handoff.py --case resume --set sole_parent=no
python -ISB research/handoff.py --case reuse --set head_identity=conflicting
python -ISB research/handoff.py --case first --set check_passed=no --set proposed=unknown
python -ISB research/handoff.py --fields
python -ISB -m unittest discover -s tests -p test_handoff.py -v
```

Choose one named example with `--case` before using `--set`. Each example
starts with all binary checks passing, a push and no matching branches or
pull requests, then applies the [case changes](handoff.py) and your overrides.
These defaults only build simulations. Use `unknown` for a missing observation,
`conflicting` for incompatible observations and `withdrawn` for retired support.
The Python function `replay` requires all 40 fields. The CLI rejects duplicate
overrides and invalid names or states with exit 2. Exit 0 means the comparison ran.

## Interpreting one attempt

**Gate** answers only the initial check-to-drafts question. A yes can still
lead to a later failure. **Route** names the candidate path after inspecting
the inventory. In each visited stage, a failed condition blocks that path.
Otherwise a gap withholds the result. The trace retains any gaps in the same
stage even when failure is decisive. Later stages are untested. The JSON
includes all inputs, visited stages, source line references and failures.
`actual_completion` and `authority` always stay null.

| Observations after common checks | Candidate | What to inspect |
| --- | --- | --- |
| No matching ref or pull | `new` | Recheck both main revisions before the ref request and again before the draft request. |
| One matching ref, no pull | `resume` | Check its name, expected tree and single parent. Recheck both revisions and the head before proposing the draft. |
| One ref and one pull | `reuse` | Require an open draft with the matching identities, tree and single parent. The model makes no inference about freshness beyond the checks visited. |
| Several matches or a pull without a ref | Blocked | Inspect the ambiguity or inconsistency. No candidate is chosen. |

The model distinguishes a hypothetical `matching_response` from a
`reuse_candidate`. For a lost draft response, compare `lost-draft-response`
with a fresh inventory in `reuse` or `closed`. A failed final comparison
in `drift` is **after** the request. It cannot prove that no draft was created.
The examples model separate snapshots. No assumption connects consecutive
runs or guarantees that observations are complete, atomic or current.

## Binding the observations

All links below pin [software-commons/.github][org]. The source names here
match [the acquisition inventory](sources.json). Ranges in traces refer to
one-based lines. Each observation is a condition supplied by the scenario.
Grouped checks abstract their underlying comparisons.

| Stage and authority | Meaning in this model |
| --- | --- |
| [Workflow lines 12–43][flow] | `direction` is check to drafts, `repository` is software-commons/.github, `main` is refs/heads/main and `event` must be push. `proposed` means the added-path output is yes. `check_passed` is the study's explicit prerequisite for the named upstream job. The output alone cannot validate a plan. |
| [Guide lines 28–44][guide] | `authorized` groups governing review, scope, consent and independent output comparison. `protected_plan` covers the reviewed addition. `prior_drafts_checked` covers recovery inspection where applicable. `environment` covers the restricted environment. These are separate procedural safeguards in this model, beyond matching the job condition. |
| [Script lines 254–277][main] | `revision` includes the exact repository, event, ref, valid commit pair and checkout. `valid_plan` covers the added path, readable plan and consumer. `access` represents configured access only. Never supply credentials. `base` matches the consumer checkout. |
| [Script lines 118–164][render] and [235–237][outputs] | `releases`, `decision`, `pins` and `outputs` cover the transition, decision binding, recognized current files, and complete path and digest comparison. The study accepts these predicates as inputs and performs no policy validation. |
| [Script lines 177–205][target] | `consumer` checks repository ID, name and default branch. `consumer_current` and `org_current` compare both main revisions. `refs` and `pulls` count returned matches, including closed pulls. `ref_name` matches the plan branch. `open`, `draft`, `head_identity` (repository ID, ref, SHA) and `base_identity` (main, SHA) describe an existing pull. |
| [Script lines 206–232][finish] | `tree_matches` and `sole_parent` bind the existing commit. Fields ending in `_before_ref` or `_before_draft` repeat the revision checks. `branch_current` checks the proposal head. Each `_received` means a usable response at that request. `returned_exact` repeats the exact open-draft comparison on the response. |

Two details matter when checking the analogy. In the script, even a reuse
path reaches a tree request. It returns the existing pull number before the
later freshness check for a new pull. The study screens ambiguous inventories
together, so it can stop earlier than the script when several refs and no
pull are visible. Its stage trace describes decision conditions. It cannot
establish whether any side effect occurred.

## Reproduction and open questions

The [mocked retry test][mock] checks a repeated call, a closed pull and a
stale base. It shares the implementation's publisher and uses simulated
responses. Independent reproduction and review remain open. In particular,
challenge a change between freshness checks, partial result lists, an
interrupted batch, and the difference between an added path and a valid
plan. The model covers one plan per attempt. It does not predict hosted
scheduler semantics, compare products, assess a live migration, prescribe
a retry limit or establish a capability-bound workflow.

The [study tests](../tests/test_handoff.py) cover the 18 named simulations,
1,215 combinations of five three-state checks and five event states, and
16 inventory pairs. They vary each active binary condition separately and
check request rejection and deterministic replay. The default JSON uses
UTF-8 and a final LF. Its SHA-256 for this model is
`e157ca7eba478414a7c3fe0e665bf6eade770d9ff5a13e6971d7774267e7b941`.

The [study plan](brief.md) records the scope and conditions for reconsideration.
The inventory retains the local Git object identities, original inspection
times, byte and excerpt hashes and opaque references to the capture. To check
a source, read its raw blob at the inventory commit and path with
`git --no-replace-objects --no-lazy-fetch cat-file blob COMMIT:PATH`
in a trusted local organization checkout. Compare SHA-256 of the full bytes
and of the half-open byte range recorded for that source. The replay checks
the inventory's LF-normalized digest. That check cannot authenticate the
source, the acquisition or its interpretation.

Credit Software Commons .github contributors. See the [original notice][notice]
and [Apache License 2.0][license] for the referenced material. The index
[notice](../NOTICE) covers authorized original contributions. Source captures
and third-party rights remain separate.

[org]: https://github.com/software-commons/.github/tree/5b3df0fffab317e1caae7eb3bbb731d7b2110079
[flow]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/.github/workflows/qualification-adopt.yml#L12-L43
[guide]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/docs/adoption-automation.md#L28-L44
[main]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/tools/qualification/adopt.py#L254-L277
[render]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/tools/qualification/adopt.py#L118-L164
[outputs]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/tools/qualification/adopt.py#L235-L237
[target]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/tools/qualification/adopt.py#L177-L205
[finish]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/tools/qualification/adopt.py#L206-L232
[mock]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/tests/qualification/test_adopt.py#L78-L135
[notice]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/NOTICE
[license]: https://github.com/software-commons/.github/blob/5b3df0fffab317e1caae7eb3bbb731d7b2110079/LICENSE
