"""Compare independent, synthetic Workflow Index cases offline. No actions or approvals."""
import argparse
import json
from pathlib import Path
import sys

from commons_engine import DataError, Engine, VERSION, digest, encode, parse

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
# Raw knowledge.json and cases.json bytes in each fixture directory.
PINS = {
    "fulfil-step": (
        "48c05d031d9c661ac1242cf4a9ad29c903e69578ec239129dd3116ea1ba79354",
        "25752a5b46c5f3e1c643e037d9143aa517821db1ae9b9b57a3f2ca74588b76b1",
    ),
    "allow-handoff": (
        "f4aeaa26a17d67e38e9b7c4e35a9b20c84e46e8ef9130c71586b4a8a03344044",
        "a02e69758b42afa2fd06ff27b1fe274f4a27b1530e04eb3565edd1ae33ce300f",
    ),
    "timely-receipt": (
        "5480ccb6023e64e5aeade55238708f7ce1f3b336f2dd2c0f91596419e8db3447",
        "831f7d5338a3e8d20e6b2daf3565861f48a48710de3f0f79182959586d68f1cb",
    ),
    "completion-evidenced": (
        "1c5341e6eee0937cdd15efdd938064873ec632248706a70254aaeede73fdea10",
        "b02273c175984b419f4f36ad4cbd26e841b978757695c40bef673467c110caee",
    ),
}


def read_fixture(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise DataError(f"fixture changed: {path.parent.name}/{path.name}")
    return parse(raw)


def probes(name, base):
    """Vary only the request. A rejected call has no Engine result."""
    if name == "fulfil-step":
        yield "manual without authorization", dict(base, operation="manual", offline=True, authorized=False)
        yield "direct while offline", dict(base, offline=True)
    if name == "allow-handoff":
        yield "reversed", dict(base, sender=base["recipient"], recipient=base["sender"])
        yield "wrong prerequisite", dict(base, prior="other")
        yield "before first attempt", dict(base, attempt=0)
        yield "over budget", dict(base, attempt=3)
        yield "over budget with dispute", dict(base, attempt=3, id="conflict")


def compare(name):
    folder = FIXTURES / name
    knowledge_pin, cases_pin = PINS[name]
    engine = Engine(read_fixture(folder / "knowledge.json", knowledge_pin))
    cases = read_fixture(folder / "cases.json", cases_pin)
    rows = []
    for number, case in enumerate(cases, start=1):
        inputs = case["inputs"]
        answer = engine.run(name, **inputs)
        if encode({k: answer[k] for k in ("value", "status")}) != encode(case["expect"]):
            raise DataError(f"{name} case {number} differs from the fixture")
        rows.append({"case": number, "label": case["case"], "inputs": inputs, "answer": answer})

    base = cases[0]["inputs"]
    for label, inputs in probes(name, base):
        rows.append({"probe": label, "inputs": inputs, "answer": engine.run(name, **inputs)})
    if name == "allow-handoff":
        for label, inputs, error in (
            ("missing prerequisite", {k: v for k, v in base.items() if k != "prior"},
             "allow-handoff: missing ['prior'], unexpected []"),
            ("unknown record", dict(base, id="missing"), "unknown identifier: 'missing'"),
        ):
            try:
                engine.run(name, **inputs)
            except DataError as exc:
                if str(exc) != error:
                    raise
                rows.append({"probe": label, "inputs": inputs, "error": str(exc)})
            else:
                raise DataError(f"Engine accepted invalid request: {label}")
    return {"operation": name, "coverage": engine.describe()["coverage"], "rows": rows}


def display(group):
    rows = group["rows"]
    first = rows[0]["answer"]
    identity = first["identity"]
    print(f"\n{group['operation']}  |  {identity['dataset']} {identity['edition']}"
          f"  |  schema {identity['schema_edition']}  |  rules {identity['rules_edition']}")
    print(first["explanation"])
    print("Inputs for #1", json.dumps(rows[0]["inputs"], sort_keys=True))
    for row in rows:
        label = f"#{row['case']} {row['label']}" if "case" in row else f"+ {row['probe']}"
        args = row["inputs"]
        changes = [f"{k}={json.dumps(args[k])}" if k in args else f"{k} omitted"
                   for k, v in rows[0]["inputs"].items() if k not in args or args[k] != v]
        if "error" in row:
            outcome = f"rejected ({row['error']})"
        else:
            answer = row["answer"]
            evidence = answer["trace"][0]["evidence"]
            outcome = f"{json.dumps(answer['value'])} {answer['status']} [{', '.join(evidence)}]"
            for item in answer["unknown"]:
                outcome += f" unknown {item['id']}.{item['field']}"
        print(f"  {label}  |  {', '.join(changes) or 'baseline'}  |  {outcome}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--operation", choices=PINS, help="show one fixture")
    parser.add_argument("--json", action="store_true", help="include complete Engine results and traces")
    args = parser.parse_args()
    if VERSION != "1.1.1":
        parser.error("use Commons Engine 1.1.1")
    try:
        groups = [compare(name) for name in ([args.operation] if args.operation else PINS)]
    except (DataError, OSError) as exc:
        parser.exit(1, f"walkthrough: {exc}\n")
    if args.json:
        sys.stdout.buffer.write(encode({"synthetic": True, "comparisons": groups}))
    else:
        print(f"Commons Engine {VERSION} | independent synthetic examples | no authorization")
        print("# = fixture case, + = extra request. Changes are relative to #1. [Evidence keys]")
        for group in groups:
            display(group)


if __name__ == "__main__":
    main()
