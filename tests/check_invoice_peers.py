"""Run explicitly with Task and Capability checkout paths, in that order."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from commons_engine import Engine, encode, parse


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "examples" / "invoice.py"


def report(*args):
    flags = ["-I"] if sys.flags.isolated else []
    output = subprocess.check_output([sys.executable, *flags, "-B", CLI, "--json", *args],
                                     timeout=60)
    return parse(output)


def rows(result):
    return {row["attempt"]: row for row in result["rows"]}


class InvoicePeerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.both = ("--task", TASK, "--capability", CAPABILITY)
        cls.baseline = report(*cls.both)
        cls.attempts = rows(cls.baseline)

    def test_full_replay(self):
        readers = {
            "task": Engine.open(TASK / "knowledge"),
            "capability": Engine.open(CAPABILITY / "fixtures" / "accept-request"),
            "workflow": Engine.open(ROOT / "fixtures" / "fulfil-step"),
        }
        for owner, reader in readers.items():
            info = self.baseline["documents"][owner]
            self.assertEqual(info["holds"], [])
            self.assertEqual(info["identity"], reader.identity)
            self.assertIsNone(info["identity"]["approval"])
        calls = 0
        for row in self.attempts.values():
            for operation, check in row["checks"].items():
                owner = {"fulfil-step": "workflow", "accept-request": "capability"}.get(
                    operation, "task")
                answer = readers[owner].run(operation, **check["inputs"])
                self.assertEqual(encode(check["answer"]), encode(answer))
                calls += 1
        self.assertEqual(calls, 75)
        self.assertEqual(encode(self.baseline), encode(report(*self.both)))

    def test_alternatives_and_cancellation(self):
        self.assertEqual({key for key, row in self.attempts.items() if row["screen"] == "matched"},
                         {"offer", "recorded", "manual"})
        for key, row in self.attempts.items():
            checks = row["checks"]
            self.assertEqual("accept-request" in checks, row["mode"] == "match")
            self.assertEqual(checks["eligible"]["answer"]["value"], {
                "unknown-strategy": "unknown", "failed-strategy": "ineligible",
                "disputed-strategy": "conflicting",
            }.get(key, "eligible"))
            completed = "complete" if key in {"recorded", "cancelled"} else "unknown"
            self.assertEqual(checks["complete"]["answer"]["value"], completed)
            self.assertEqual(checks["assess"]["answer"]["value"],
                             "cancelled" if key == "cancelled" else completed)
        credit = self.attempts["wrong-object"]
        self.assertIs(credit["checks"]["accept-request"]["answer"]["value"], True)
        self.assertEqual(credit["reasons"], ["invoice required"])
        self.assertEqual(self.attempts["disputed-import"]["reasons"],
                         ["accept-request evidence conflicting", "request unresolved"])
        disputed = self.attempts["disputed-import"]["checks"]["accept-request"]["answer"]
        self.assertEqual(disputed["unknown"], [{"field": "maxBatch", "id": "conflict"}])
        self.assertIsNone(disputed["value"])
        self.assertEqual(self.attempts["two-failures"]["reasons"],
                         ["step rejected", "request rejected", "import required"])

    def test_each_absent_stale_withdrawn_and_wrong_edition(self):
        for owner, root, peer, other in (("task", TASK, "capability", CAPABILITY),
                                        ("capability", CAPABILITY, "task", TASK)):
            with tempfile.TemporaryDirectory() as tmp:
                path = self.baseline["documents"][owner]["path"]
                doc = parse((root / path).read_bytes())
                doc["edition"] = "9.9.9"
                target = Path(tmp) / path
                target.parent.mkdir(parents=True)
                target.write_bytes(encode(doc))
                for args, reason in (
                    ((), "missing"),
                    (("--" + owner, root, "--withdraw", owner), "withdrawn"),
                    (("--" + owner, root, "--stale", owner), "stale"),
                    (("--" + owner, tmp), "different-document"),
                ):
                    trial = report("--" + peer, other, *args)
                    self.assertEqual(trial["documents"][owner]["holds"], [reason])
                    for key, row in rows(trial).items():
                        base = self.attempts[key]
                        if owner not in row["needs"]:
                            self.assertEqual(row, base)
                            continue
                        self.assertEqual(row["screen"], "withheld")
                        self.assertIn(f"{owner} {reason}", row["reasons"])
                        for op, check in row["checks"].items():
                            affected = (op == "accept-request" if owner == "capability"
                                        else op in {"inspect", "eligible", "complete", "assess"})
                            if affected:
                                self.assertIsNone(check["answer"])
                            else:
                                self.assertEqual(check, base["checks"][op])

    def test_unbound_conditions_do_not_borrow_peer_support(self):
        for peer in ("context", "engineering-practice"):
            trial = report(*self.both, "--require", peer)
            for key, row in rows(trial).items():
                self.assertEqual(row["screen"], "withheld")
                self.assertIn(f"{peer} unavailable for this example", row["reasons"])
                self.assertEqual(row["checks"], self.attempts[key]["checks"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("capability", type=Path)
    args = parser.parse_args()
    TASK, CAPABILITY = args.task, args.capability
    unittest.main(argv=[sys.argv[0], "-v"])
