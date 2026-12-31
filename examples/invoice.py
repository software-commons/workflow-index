"""Rehearse independent invoice attempts against pinned local documents. No actions or approvals."""
import argparse
from pathlib import Path
import sys

from commons_engine import DataError, Engine, VERSION, digest, encode, parse

ROOT = Path(__file__).resolve().parents[1]
# Exact bytes precede parsing. Engine identities in the report refer to canonical documents.
DOCUMENTS = {
    "workflow": ("fixtures/fulfil-step/knowledge.json",
                 "48c05d031d9c661ac1242cf4a9ad29c903e69578ec239129dd3116ea1ba79354"),
    "task": ("knowledge/knowledge.json",
             "37ba0116aaee665b7edef568686271b5404338b0d6cb65af06b1ce2208909723"),
    "capability": ("fixtures/accept-request/knowledge.json",
                   "3487edd7762897c0dc6ac4f7c4bd47c25cc791fcbb86d3e2ab2f6090951f3cac"),
}
GOAL = "59f1bd4335d149b188d4cfc15db76e3f"
METHODS = {"match": "3f331da7df0e4e9a98c0ea611265d3ec",
           "manual": "ef026498c807413e8bbd9d4307a6e773"}
NOTICE = ("Illustrative local comparison only. The links are assumptions. "
          "No approval, permission or actual completion follows.")


def load(name, root, stale, withdrawn):
    path, pin = DOCUMENTS[name]
    holds = []
    info = {"owner": f"software-commons/{name}-index", "path": path,
            "expected": pin, "holds": holds}
    if name in stale:
        holds.append("stale")
    if name in withdrawn:
        holds.append("withdrawn")
    if root is None:
        holds.append("missing")
    else:
        try:
            with (root / path).open("rb") as stream:
                raw = stream.read(2_100_001)
        except FileNotFoundError:
            holds.append("missing")
        except OSError:
            holds.append("unreadable")
        else:
            if len(raw) > 2_100_000:
                holds.append("oversize")
            else:
                info["supplied"] = digest(raw)
                if info["supplied"] != pin:
                    holds.append("different-document")
    if holds:
        return info, None
    reader = Engine(parse(raw))
    info["identity"] = reader.identity
    return info, reader


def scenarios():
    # One hypothetical invoice and receipt set per attempt. No prior state carries over.
    conditions = ["strategy available", "no cost discrepancy with quantity matched",
                  "no quantity discrepancy with cost matched"]
    observed = ["receipt available", "within applicable tolerance", "match executed",
                "batch matched documents"]
    request = dict(id="premise", operation="import", kind="invoice",
                   output="receipt", count=1, authorized=True)
    batch = dict(mode="match", offline=False, authorized=True, request=request,
                 proved=conditions, failed=[], cancelled=False)
    yield "offer", batch
    yield "recorded", dict(batch, proved=conditions + observed)
    yield "cancelled", dict(batch, proved=conditions + observed, cancelled=True)
    yield "wrong-object", dict(batch, request=dict(request, kind="credit"))
    yield "no-import-permission", dict(batch, request=dict(request, authorized=False))
    yield "disputed-import", dict(batch, request=dict(request, id="conflict"))
    yield "two-failures", dict(batch, authorized=False, request=dict(request, operation="export"))
    yield "unknown-strategy", dict(batch, proved=conditions[1:])
    yield "failed-strategy", dict(batch, proved=conditions[1:], failed=conditions[:1])
    yield "disputed-strategy", dict(batch, failed=conditions[:1])
    # Separate manual example with the invoice already present. No import request.
    manual = dict(mode="manual", offline=True, authorized=True, request=None,
                  proved=["summary matching available", "receipts selectable"],
                  failed=[], cancelled=False)
    yield "manual", manual
    yield "manual-online", dict(manual, offline=False)
    yield "manual-denied", dict(manual, authorized=False)


def compare(name, attempt, readers, documents, require):
    mode = attempt["mode"]
    method = METHODS[mode]
    checks = {}
    reasons = [f"{peer} unavailable for this example" for peer in sorted(set(require))]

    def call(peer, operation, /, **inputs):
        reader = readers[peer]
        if reader is None:
            checks[operation] = {"inputs": inputs, "answer": None}
            return None
        answer = reader.run(operation, **inputs)
        checks[operation] = {"inputs": inputs, "answer": answer}
        if answer["status"] != "unqualified" or answer["unknown"]:
            reasons.append(f"{operation} evidence {answer['status']}")
        return answer["value"]

    request = attempt["request"]
    if (mode == "match") != (request is not None):
        raise DataError("only the batch route needs an import request")
    needed = ["workflow", "task"] + (["capability"] if mode == "match" else [])
    for peer in needed:
        reasons.extend(f"{peer} {hold}" for hold in documents[peer]["holds"])

    step = call("workflow", "fulfil-step", id="premise", task="verify", operation=mode,
                offline=attempt["offline"], authorized=attempt["authorized"])
    if readers["workflow"] is not None and step is not True:
        reasons.append("step rejected" if step is False else "step unresolved")
    if request is not None:
        offer = call("capability", "accept-request", **request)
        if readers["capability"] is not None and offer is not True:
            reasons.append("request rejected" if offer is False else "request unresolved")
        if request["operation"] != "import":
            reasons.append("import required")
        if request["kind"] != "invoice":
            reasons.append("invoice required")

    # Check the concrete method against the assumed mapping, even without Capability.
    record = call("task", "inspect", id=method)
    if readers["task"] is not None:
        if not record:
            raise DataError("no Task method")
        facts = record["facts"]
        if (record["id"] != method or facts["kind"]["value"] != "method"
                or GOAL not in facts["parents"]["value"]
                or facts["object"]["value"] != "invoice"
                or facts["outcome"]["value"] != "receipt match recorded"
                or facts["unit"]["value"] != "one invoice and its receipt set"):
            raise DataError("Task method outside the example scope")
    supplied = dict(id=method, proved=attempt["proved"], failed=attempt["failed"])
    eligible = call("task", "eligible", **supplied)
    if readers["task"] is not None and eligible != "eligible":
        reasons.append(f"eligibility {eligible}")
    call("task", "complete", **supplied)
    call("task", "assess", cancelled=attempt["cancelled"], **supplied)
    if attempt["cancelled"]:
        reasons.append("cancelled")
    return {"attempt": name, "mode": mode, "needs": needed, "checks": checks,
            "screen": "withheld" if reasons else "matched", "reasons": reasons}


def replay(task=None, capability=None, *, stale=(), withdrawn=(), require=(), attempt=None):
    if VERSION != "1.1.1":
        raise DataError("use Commons Engine 1.1.1")
    if not set(stale).union(withdrawn) <= DOCUMENTS.keys():
        raise DataError("unknown local document")
    documents, readers = {}, {}
    for name, root in (("workflow", ROOT), ("task", task), ("capability", capability)):
        documents[name], readers[name] = load(name, root, stale, withdrawn)
    return {"notice": NOTICE, "task_id": GOAL, "documents": documents,
            "required_elsewhere": sorted(set(require)),
            "rows": [compare(name, row, readers, documents, require)
                     for name, row in scenarios() if attempt is None or name == attempt]}


def display(report):
    print(report["notice"])
    print("Matched covers only that row's assumptions. Task observations are independent.")
    print("Manual assumes an existing invoice and skips import. No combined result is qualified.")
    for name, info in report["documents"].items():
        if info["holds"]:
            print(name, ", ".join(info["holds"]))
        else:
            print(name, info["identity"]["dataset"], info["identity"]["edition"])
    print(f"\n{'Attempt':<22} {'Screen':<10} {'Eligible?':<13} {'Completion':<12} Assessment")
    for row in report["rows"]:
        def value(key):
            answer = row["checks"][key]["answer"]
            return answer["value"] if answer else "-"
        print(f"{row['attempt']:<22} {row['screen']:<10} {value('eligible'):<13} "
              f"{value('complete'):<12} {value('assess')}")
        if row["reasons"]:
            print("  " + ", ".join(row["reasons"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=Path, help="Task Index checkout")
    parser.add_argument("--capability", type=Path, help="Capability Index checkout")
    parser.add_argument("--attempt", choices=[name for name, _ in scenarios()],
                        help="show a single attempt")
    parser.add_argument("--stale", action="append", choices=DOCUMENTS, default=[],
                        help="simulate a stale input")
    parser.add_argument("--withdraw", action="append", choices=DOCUMENTS, default=[],
                        help="simulate withdrawal of a document")
    parser.add_argument("--require", action="append", choices=["context", "engineering-practice"],
                        default=[], help="simulate a requirement outside the example")
    parser.add_argument("--json", action="store_true", help="include inputs and full Engine traces")
    args = parser.parse_args()
    try:
        result = replay(args.task, args.capability, stale=args.stale,
                        withdrawn=args.withdraw, require=args.require, attempt=args.attempt)
    except DataError as exc:
        parser.exit(1, f"invoice: {exc}\n")
    if args.json:
        sys.stdout.buffer.write(encode(result))
    else:
        display(result)


if __name__ == "__main__":
    main()
