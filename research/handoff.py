"""Compare hypothetical adoption draft attempts. No repository or network access."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


REVISION = "5b3df0fffab317e1caae7eb3bbb731d7b2110079"
SOURCES = "7389d2ba007a504889dca338b7e10121d83bfeac7f0e8ebd6cd15cf3abb665c8"
GAPS = ("unknown", "conflicting", "withdrawn")
CHECKS = {
    "gate": ("workflow:12-43", "direction repository main event proposed check_passed"),
    "review": ("guide:28-44", "authorized protected_plan prior_drafts_checked environment"),
    "preflight": ("script:254-273", "revision valid_plan access base"),
    "render": ("script:118-164,235-237", "releases decision pins outputs"),
    "target": ("script:177-191", "consumer consumer_current org_current"),
    "inventory": ("script:192-205,211-213", "refs pulls"),
    "open_draft": ("script:196-205", "ref_name open draft head_identity base_identity"),
    "tree_request": ("script:206-209", "tree_received"),
    "branch": ("script:211-216", "ref_name tree_matches sole_parent"),
    "commit_request": ("script:217-218", "commit_received"),
    "before_ref": ("script:186-189,219", "consumer_before_ref org_before_ref"),
    "ref_request": ("script:220", "ref_received"),
    "before_draft": ("script:186-189,223-224", "consumer_before_draft org_before_draft branch_current"),
    "draft_request": ("script:229", "draft_received"),
    "response": ("script:196-200,230-232", "returned_exact"),
}
FIELDS = {key: ("yes", "no") for _, keys in CHECKS.values() for key in keys.split()}
FIELDS["refs"] = FIELDS["pulls"] = ("none", "one", "many")
FIELDS["event"] = ("push", "pull_request", "merge_group", "other")
DEFAULTS = {name: values[0] for name, values in FIELDS.items()}
EXISTING = {"refs": "one", "pulls": "one"}
CASES = {
    "first": {},
    "pull-request": {"event": "pull_request", "proposed": "no"},
    "queue": {"event": "merge_group", "proposed": "no"},
    "edit": {"proposed": "no"},
    "check-failed": {"check_passed": "no", "proposed": "unknown"},
    "unverified": {"authorized": "unknown"},
    "changed-output": {"outputs": "no"},
    "moved-base": {"consumer_before_ref": "no"},
    "lost-ref-response": {"ref_received": "unknown"},
    "resume": {"refs": "one"},
    "collision": {"refs": "one", "tree_matches": "no"},
    "branch-moved": {"refs": "one", "branch_current": "no"},
    "lost-draft-response": {"draft_received": "unknown"},
    "drift": {"returned_exact": "no"},
    "reuse": EXISTING,
    "closed": {**EXISTING, "open": "no"},
    "disputed": {**EXISTING, "head_identity": "conflicting"},
    "ambiguous": {"refs": "many", "pulls": "unknown"},
}


def validate(inputs):
    if type(inputs) is not dict or inputs.keys() != FIELDS.keys():
        raise ValueError("expected exactly the declared observation fields")
    for name, value in inputs.items():
        if type(value) is not str or value not in FIELDS[name] + GAPS:
            raise ValueError(f"invalid observation for {name}")


def replay(inputs):
    """Evaluate only the gates reached by this hypothetical attempt."""
    validate(inputs)
    trace = []
    result = dict(inputs=inputs.copy(), handoff=None, route=None, trace=trace,
                  actual_completion=None, authority=None)

    def passes(stage):
        locator, names = CHECKS[stage]
        seen = {key: inputs[key] for key in names.split()}
        gaps = {k: v for k, v in seen.items() if v in GAPS}
        failures = [k for k, v in seen.items() if v in ("no", "many")
                    or (k == "event" and v not in GAPS and v != "push")]
        if stage == "inventory" and seen == {"refs": "none", "pulls": "one"}:
            failures.append("pull_without_ref")
        state = "blocked" if failures else "withheld" if gaps else "pass"
        trace.append(dict(stage=stage, source=locator, observations=seen,
                          state=state, failures=failures, gaps=gaps))
        if stage == "gate":
            result["handoff"] = {"blocked": False, "withheld": None, "pass": True}[state]
        if state != "pass":
            result["outcome"] = state
        return state == "pass"

    for stage in ("gate", "review", "preflight", "render", "target", "inventory"):
        if not passes(stage):
            return result
    existing = inputs["pulls"] == "one"
    branch = inputs["refs"] == "one"
    result["route"] = "reuse" if existing else "resume" if branch else "new"
    if existing and not passes("open_draft"):
        return result
    if not passes("tree_request"):
        return result
    if branch:
        if not passes("branch"):
            return result
        if existing:
            result["outcome"] = "reuse_candidate"
            return result
    else:
        for stage in ("commit_request", "before_ref", "ref_request"):
            if not passes(stage):
                return result
    for stage in ("before_draft", "draft_request", "response"):
        if not passes(stage):
            return result
    result["outcome"] = "matching_response"
    return result


def run(case, changes):
    return dict(case=case, **replay({**DEFAULTS, **CASES[case], **changes}))


def report(case, changes):
    raw = Path(__file__).with_name("sources.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != SOURCES:
        raise ValueError("source inventory changed")
    if changes and case is None:
        raise ValueError("select a single --case for changes")
    rows = [run(key, changes) for key in ([case] if case else CASES)]
    return dict(study="WI-DRAFT-01/0.1.0", provisional=True, simulated=True,
                source_commit=REVISION, sources_sha256_lf=SOURCES, rows=rows)


def describe(row):
    last = row["trace"][-1]
    issues = last["failures"] + [f"{k}={v}" for k, v in last["gaps"].items()]
    detail = ", ".join(issues) or last["stage"]
    handoff = {True: "yes", False: "no", None: "?"}[row["handoff"]]
    return (f"{row['case']:<20} {handoff:>3}  {row['route'] or '-':<7} "
            f"{row['outcome']:<18} {detail}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--set", action="append", default=[], metavar="FIELD=STATE")
    parser.add_argument("--fields", action="store_true", help="list input choices")
    parser.add_argument("--json", action="store_true", help="include all observations and gates")
    args = parser.parse_args()
    if args.fields:
        if args.case or args.set or args.json:
            parser.error("--fields takes no other options")
        for name, values in FIELDS.items():
            print(name, *values, *GAPS)
        return
    changes = {}
    for text in args.set:
        name, sep, value = text.partition("=")
        if not sep or name not in FIELDS or name in changes:
            parser.error("expected distinct FIELD=STATE pairs, see --fields")
        changes[name] = value
    try:
        data = report(args.case, changes)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        text = json.dumps(data, separators=(",", ":"), sort_keys=True)
        sys.stdout.buffer.write(text.encode() + b"\n")
    else:
        print("Provisional simulation. No action, approval or proof of completion.")
        print("Case                 Gate Route   Outcome            Last check or issue")
        for row in data["rows"]:
            print(describe(row))


if __name__ == "__main__":
    main()
