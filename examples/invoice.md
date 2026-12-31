# Does accepting an invoice mean it matched?

Suppose an automated route needs an invoice import before matching. A
separate manual route starts with the invoice already present. Try 13
independent attempts. The offer in the first attempt accepts the request,
yet completion stays unknown. In another attempt a valid request is for
credit, so the invoice check fails.

This is an offline illustration. Only the Task input is a candidate.
The other two documents are synthetic fixtures. No result authorizes work,
establishes actual completion, binds a real product or qualifies a combined
process. Every link between documents below is an example assumption.

## Run from the Workflow Index root

Use Python 3.12. Set `READER`, `TASK` and `CAPABILITY` to absolute paths of
trusted, clean local checkouts of [Commons Engine 1.1.1][reader],
[Task Index 1.0.2][task] and [Capability Index][cap]. No downloads or
installation are needed. In a POSIX shell run the following.

```sh
set -eu
test "$(git -C "$READER" rev-parse HEAD)" = a86b40ced8a6c064b47033a14bcfcbd16f16a35f
test "$(git -C "$TASK" rev-parse HEAD)" = 8f86a7b9111d10138da4b0b1ce0c285843858295
test "$(git -C "$CAPABILITY" rev-parse HEAD)" = 17c1d2504c16b5e6078d8d5a280e96eec5f6b873
export PYTHONPATH="$READER"
python -B examples/invoice.py --task "$TASK" --capability "$CAPABILITY"
python -B examples/invoice.py --task "$TASK" --capability "$CAPABILITY" --attempt wrong-object --json
python -B examples/invoice.py --task "$TASK" --capability "$CAPABILITY" --withdraw capability
python -B examples/invoice.py --task "$TASK" --stale task
python -B examples/invoice.py
python -B -m unittest discover -s tests -v
python -B tests/check_invoice_peers.py "$TASK" "$CAPABILITY"
```

The final command runs a separate integration suite with both local inputs.
It repeats the 75 Engine calls and checks every answer, then tries missing,
withdrawn, stale and wrong-edition inputs. Ordinary CI needs neither peer.
Use `--json` to retain each request, answer, identity, explanation and trace.
Keep these results private with the original credits and terms.

## Read the rows

Each row concerns one hypothetical invoice and its receipt set on one
attempt. The rows are alternatives. None inherits observations from another.
The [example](invoice.py) pairs exact method IDs under Task objective
`59f1bd4335d149b188d4cfc15db76e3f` with the following local checks.

| Route | Assumptions for this screen |
| --- | --- |
| Automated | The Task batch method is eligible. The [Workflow step](../fixtures/fulfil-step/knowledge.json) accepts `verify` with `match`. The [Capability fixture][offer] accepts the proposed import of one invoice with a receipt output. |
| Manual | The Task manual selection method is eligible. The Workflow step accepts `verify` with `manual` only when automation is offline and that step is authorized. This separate check skips import and cannot establish a capability-bound process. |

The import and step permissions are distinct hypothetical inputs. Neither
establishes method eligibility. The offer describes a possible import only.
Its output label `receipt` supplies no Task observation, matching capability
or evidence that anything ran. Workflow's `verify` is a placeholder for this
comparison. No identity between datasets is implied.

- **offer** matches the screen with unknown completion. **recorded** adds
  four explicit observations. **cancelled** retains those observations, so
  Task completion is still complete while assessment becomes cancelled and
  the screen is withheld.
- **wrong-object** receives a positive offer for credit. The example requires
  an invoice. **two-failures** keeps the step rejection, rejected request
  and wrong operation together.
- **disputed-import** retains the contested batch limit. Compare
  **unknown-strategy**, **failed-strategy** and **disputed-strategy** to see
  omitted, denied and inconsistent prerequisites.
- **manual** still matches when Capability is missing or withdrawn.
  **manual-online** and **manual-denied** fail the Workflow step.

`matched` means only that the route-specific screen above passed for these
assumptions without cancellation. A withheld screen includes reasons.
Read each independent Task and fixture result. No document carries approval.
An unresolved input is not evidence that the route is impossible.

## Boundaries and replay

The script checks the exact bytes in [DOCUMENTS](invoice.py) before parsing.
The `expected` and `supplied` hashes cover raw files. Engine identities use
canonical documents and can have different digests. A wrong edition or
changed file yields `different-document` and no answer from that document.
No check authenticates a publisher, a right to reuse data or present validity.
Apply `--withdraw` and `--stale` to simulate holds on whole documents, never
to change their history. The comparisons remain readable even if every row
is withheld. Exit status alone cannot establish readiness.

This example assigns no roles or sector applicability and instantiates no
review handoff. It retains the historical Task scope without inferring
applicability elsewhere. Try `--require context` for a role or sector binding
or `--require engineering-practice` for a review handoff. Either condition
withholds every screen. No binding for those inputs is available here.
The [adoption rules](../ADOPTION.md) still require qualified Task and
Capability inputs and any applicable conditional peers before a real
combined output can be asserted.

Credit [Software Commons Task Index][task] and its contributors for 1.0.2
and [Software Commons Capability Index contributors][cap] for the 0.1.0
fixture at the commits above. This example references their records and
adapts request inputs into hypothetical scenarios. It bundles neither peer.
Retain the [Task notice][task-notice], including O*NET credits, modifications,
trademark and exclusions, and the [Capability notice][cap-notice].
See [Workflow credits and exclusions](../NOTICE). Authorized original
data and documentation use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Existing and third-party terms still apply.

[reader]: https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f
[task]: https://github.com/software-commons/task-index/tree/8f86a7b9111d10138da4b0b1ce0c285843858295
[cap]: https://github.com/software-commons/capability-index/tree/17c1d2504c16b5e6078d8d5a280e96eec5f6b873
[offer]: https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/fixtures/accept-request/knowledge.json
[task-notice]: https://github.com/software-commons/task-index/blob/8f86a7b9111d10138da4b0b1ce0c285843858295/NOTICE
[cap-notice]: https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/NOTICE
