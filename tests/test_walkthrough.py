"""Check the example as a reader would, including exact fixture replay."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from commons_engine import Engine, encode, parse

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "examples" / "walkthrough.py"


def run_cli(*args, script=CLI):
    flags = ["-I"] if sys.flags.isolated else []  # CI supplies the reader via PYTHONPATH.
    return subprocess.run([sys.executable, *flags, "-B", script, *args], capture_output=True)


class WalkthroughTests(unittest.TestCase):
    def test_all_cases_keep_request_identity_explanation_and_evidence(self):
        run = run_cli("--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        report = parse(run.stdout)
        self.assertIs(report["synthetic"], True)
        self.assertEqual(run.stdout, encode(report))
        self.assertEqual(run.stdout, run_cli("--json").stdout)
        groups = report["comparisons"]
        disputed = {"fulfil-step": "task", "allow-handoff": "recipient",
                    "timely-receipt": "deadline", "completion-evidenced": "finalStep"}
        self.assertEqual([g["operation"] for g in groups], list(disputed))
        for group in groups:
            name = group["operation"]
            folder = ROOT / "fixtures" / name
            reader = Engine.open(folder)
            self.assertEqual(group["coverage"], reader.describe()["coverage"])
            cases = parse((folder / "cases.json").read_bytes())
            rows = [r for r in group["rows"] if "case" in r]
            for i, (row, case) in enumerate(zip(rows, cases, strict=True), start=1):
                with self.subTest(operation=name, case=i):
                    answer = reader.run(name, **case["inputs"])
                    self.assertEqual(encode(row), encode({"case": i, "label": case["case"],
                                     "inputs": case["inputs"], "answer": answer}))
                    self.assertIs(answer["value"], case["expect"]["value"])
                    self.assertEqual(answer["status"], case["expect"]["status"])
                    self.assertIsNone(answer["identity"]["approval"])
                    if case["case"] == "conflict":
                        self.assertEqual(answer["unknown"], [{"id": "conflict", "field": disputed[name]}])

    def test_handoff_rejections_and_dispute_remain_distinct(self):
        report = parse(run_cli("--operation", "allow-handoff", "--json").stdout)
        group, = report["comparisons"]
        rows = {r["probe"]: r for r in group["rows"] if "probe" in r}
        base = group["rows"][0]["inputs"]
        for label, change in [
            ("reversed", {"sender": "review", "recipient": "intake"}),
            ("wrong prerequisite", {"prior": "other"}),
            ("before first attempt", {"attempt": 0}),
            ("over budget", {"attempt": 3}),
            ("over budget with dispute", {"attempt": 3, "id": "conflict"}),
        ]:
            answer = rows[label]["answer"]
            self.assertEqual(rows[label]["inputs"], base | change)
            self.assertIs(answer["value"], False)
            contested = "id" in change
            self.assertEqual(answer["status"], "conflicting" if contested else "unqualified")
            unknown = [{"id": "conflict", "field": "recipient"}] if contested else []
            self.assertEqual(answer["unknown"], unknown)
        missing = rows["missing prerequisite"]
        self.assertNotIn("prior", missing["inputs"])
        self.assertEqual(missing["error"], "allow-handoff: missing ['prior'], unexpected []")
        unknown = rows["unknown record"]
        self.assertEqual(unknown["error"], "unknown identifier: 'missing'")
        self.assertNotIn("answer", missing)
        self.assertNotIn("answer", unknown)

    def test_manual_comparison_is_readable(self):
        run = run_cli("--operation", "fulfil-step")
        self.assertEqual(run.returncode, 0, run.stderr)
        text = run.stdout.decode()
        self.assertIn('operation="manual"  |  false unqualified', text)
        self.assertIn('operation="manual", offline=true  |  true unqualified', text)
        self.assertIn("authorized=false  |  false unqualified", text)
        self.assertIn("direct while offline  |  offline=true  |  false unqualified", text)
        self.assertIn("null conflicting [conflict, fixture] unknown conflict.task", text)
        self.assertNotIn("allow-handoff", text)

    def test_reject_external_inputs_or_changed_bytes_without_partial_output(self):
        for args in [("--operation", "../other"), ("--input", "real.json")]:
            run = run_cli(*args)
            self.assertEqual((run.returncode, run.stdout), (2, b""))
        for filename in ("knowledge.json", "cases.json"):
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                shutil.copytree(ROOT / "fixtures", root / "fixtures")
                (root / "examples").mkdir()
                script = shutil.copy(CLI, root / "examples")
                path = root / "fixtures" / "completion-evidenced" / filename
                path.write_bytes(path.read_bytes() + b" ")
                run = run_cli("--json", script=script)
                self.assertEqual((run.returncode, run.stdout), (1, b""))
                self.assertEqual(run.stderr.decode().strip(),
                                 f"walkthrough: fixture changed: completion-evidenced/{filename}")
