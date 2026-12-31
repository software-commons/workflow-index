"""The local Workflow examples must stay usable when peer checkouts are absent."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from commons_engine import Engine, digest, encode, parse


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "examples" / "invoice.py"


def run(*args):
    flags = ["-I"] if sys.flags.isolated else []
    return subprocess.run([sys.executable, *flags, "-B", CLI, *args], capture_output=True,
                          timeout=30)


class InvoiceTests(unittest.TestCase):
    def report(self, *args):
        p = run("--json", *args)
        self.assertEqual(p.returncode, 0, p.stderr)
        obj = parse(p.stdout)
        self.assertEqual(p.stdout, encode(obj))
        return obj

    def test_missing_peers_preserve_local_decisions(self):
        report = self.report()
        self.assertEqual(len(report["rows"]), 13)
        reader = Engine.open(ROOT / "fixtures" / "fulfil-step")
        for row in report["rows"]:
            self.assertEqual(row["screen"], "withheld")
            self.assertIn("task missing", row["reasons"])
            batch = row["mode"] == "match"
            self.assertEqual("capability missing" in row["reasons"], batch)
            self.assertEqual("accept-request" in row["checks"], batch)
            for operation, check in row["checks"].items():
                if operation == "fulfil-step":
                    self.assertEqual(check["answer"], reader.run(operation, **check["inputs"]))
                else:
                    self.assertIsNone(check["answer"])
        self.assertEqual(self.report("--attempt", "offer")["rows"], report["rows"][:1])
        self.assertIn(b"task missing", run().stdout)

    def test_missing_withdrawn_and_unbound_reasons_accumulate(self):
        report = self.report("--attempt", "offer", "--withdraw", "task", "--stale", "workflow",
                             "--require", "context", "--require", "engineering-practice")
        row, = report["rows"]
        self.assertEqual(row["screen"], "withheld")
        self.assertCountEqual(row["reasons"], [
            "task missing", "task withdrawn", "capability missing", "workflow stale",
            "context unavailable for this example",
            "engineering-practice unavailable for this example",
        ])
        self.assertTrue(all(item["answer"] is None for item in row["checks"].values()))

    def test_wrong_inputs_are_withheld_before_interpretation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            task = path / "knowledge" / "knowledge.json"
            cap = path / "fixtures" / "accept-request" / "knowledge.json"
            for target in (task, cap):
                target.parent.mkdir(parents=True)
            bad = b"{"
            task.write_bytes(bad)
            cap.write_bytes(b" " * 2_100_001)
            report = self.report("--task", tmp, "--capability", tmp, "--attempt", "two-failures")
            self.assertEqual(report["documents"]["task"]["supplied"], digest(bad))
            self.assertEqual(report["rows"][0]["reasons"], [
                "task different-document", "capability oversize", "step rejected", "import required"
            ])

    def test_misspelled_simulations_do_not_run(self):
        for flag in ("--withdraw", "--stale", "--require", "--attempt"):
            p = run(flag, "other", "--json")
            self.assertEqual(p.returncode, 2)
            self.assertEqual(p.stdout, b"")
