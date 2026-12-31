# Compare workflow decisions offline

When does a manual step satisfy the fixture? What happens on the third handoff
attempt? Can a proposal prove completion? Try each question independently.
These synthetic examples have no shared process identity. No answer authorizes
work, executes a step or establishes what happened in a real process.

## Run

Use Python 3.12 and a clean local copy of
[Commons Engine 1.1.1](https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f).
From the Workflow Index root in a POSIX shell, set `READER` to the absolute
path of that checkout. No installation or network access is needed.

```sh
set -eu
test "$(git -C "$READER" rev-parse HEAD)" = "a86b40ced8a6c064b47033a14bcfcbd16f16a35f"
export PYTHONPATH="$READER"
python -B examples/walkthrough.py --operation fulfil-step
python -B examples/walkthrough.py --operation allow-handoff
python -B examples/walkthrough.py
python -B examples/walkthrough.py --operation timely-receipt --json
python -B -m unittest discover -s tests -v
```

With that exact reader already installed in a clean virtual environment,
use `python -I -B examples/walkthrough.py` instead. Isolated mode ignores
`PYTHONPATH`. Add `--help` for the full list of operation names.

## Read a comparison

`#1` shows the complete baseline request. Each subsequent line shows the inputs
that differ from **that same baseline**. Numbers follow each `cases.json` in
file order, starting at one. A `+` marks an extra request made in memory.
Brackets list the evidence keys the Engine used. For example, in
[allow-handoff](../fixtures/allow-handoff/cases.json) compare these lines.

```text
#3 boundary  |  attempt=2  |  true unqualified [fixture, premise]
+ over budget  |  attempt=3  |  false unqualified [fixture, premise]
+ over budget with dispute  |  id="conflict", attempt=3  |  false conflicting [conflict, fixture] unknown conflict.recipient
```

The third attempt exceeds the budget even when the recipient is disputed.
The Engine keeps that dispute visible. With attempt 1 the same dispute leaves
the value `null` (case 4). A wrong prerequisite gives `false`. Omitting
`prior` or naming an unknown record rejects the request before any decision.

| Fixture | What to compare |
| --- | --- |
| [One step](../fixtures/fulfil-step/knowledge.json) | For `verify`, compare direct `match` with `manual` in cases 2 and 3. The manual fallback needs both `offline=true` and `authorized=true`. The authorization flag is a synthetic input. |
| [Exception handoff](../fixtures/allow-handoff/knowledge.json) | After `check`, compare intake to review with a return to intake, a reversal and attempts 0 through 3. The fixture tests the stated prior step without executing it. |
| [Timeliness](../fixtures/timely-receipt/knowledge.json) | For case-7 compare ticks 9, 10, 20 and 21. Both endpoints count. With `hasTrigger=false`, the trace fails to establish timeliness. Actual timing remains unknown. |
| [Completion evidence](../fixtures/completion-evidenced/knowledge.json) | Compare a proposal with an execution for run-2, review-v3, step 4. Check a different run, a revoked receipt and receipts before or at the step tick. A proposal leaves actual completion unknown. |

## Inspect the trace

Use `--json` for every input and the complete Engine answer. In each comparison,
`rows` pairs the request with `answer` or a rejection `error`. Inspect
`answer.trace` for evidence revisions, locators and states. Check `unknown`
alongside `value` and `status`. Each answer includes its explanation, identity,
dataset, schema and rule editions, and operation and input digests.

Only the [four fixture pairs](../fixtures) from
[`6534cc6`](https://github.com/software-commons/workflow-index/tree/6534cc6eea1ac221e19a3c0e58a68dc336cf0d3e/fixtures)
are accepted. The script checks their raw SHA-256 digests and compares each
numbered answer to its stored value and status. It accepts no external data,
peer indexes or approvals. The checks support replay only. See the
[review and qualification limits](../ADOPTION.md).
