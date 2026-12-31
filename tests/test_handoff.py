"""Acceptance cases for the provisional, offline WI-DRAFT-01 study."""
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "research" / "handoff.py"
spec = spec_from_file_location("handoff", SCRIPT)
model = module_from_spec(spec)
spec.loader.exec_module(model)


def cli(*args):
    return subprocess.run([sys.executable, "-ISB", SCRIPT, *args], capture_output=True, timeout=15)


def stages(row):
    return [step["stage"] for step in row["trace"]]


class HandoffTests(unittest.TestCase):
    def test_full_routes_including_the_tree_request_on_reuse(self):
        common = "gate review preflight render target inventory "
        expected = {
            "first": "tree_request commit_request before_ref ref_request before_draft draft_request response",
            "resume": "tree_request branch before_draft draft_request response",
            "reuse": "open_draft tree_request branch",
        }
        for case, suffix in expected.items():
            row = model.run(case, {})
            self.assertEqual(stages(row), (common + suffix).split())
            self.assertEqual(row["outcome"], "reuse_candidate" if case == "reuse" else "matching_response")
            self.assertTrue(all(step["state"] == "pass" for step in row["trace"]))

    def test_handoff_truth_table(self):
        fields = "direction repository main proposed check_passed".split()
        for flags in product(("yes", "no", "unknown"), repeat=5):
            for event in ("push", "pull_request", "merge_group", "other", "unknown"):
                row = model.run("first", dict(zip(fields, flags), event=event))
                fail = "no" in flags or event in ("pull_request", "merge_group", "other")
                gap = "unknown" in flags or event == "unknown"
                self.assertIs(row["handoff"], False if fail else None if gap else True)
                if gap or fail:
                    self.assertEqual(stages(row), ["gate"])
                self.assertEqual(set(row["trace"][0]["gaps"]),
                                 {k for k, v in row["inputs"].items() if v == "unknown"})

    def test_inventory_alternatives(self):
        for refs, outcomes in {
            "none": ["new", "blocked", "blocked", "withheld"],
            "one": ["resume", "reuse", "blocked", "withheld"],
            "many": ["blocked"] * 4,
            "unknown": ["withheld", "withheld", "blocked", "withheld"],
        }.items():
            for pulls, expected in zip(("none", "one", "many", "unknown"), outcomes, strict=True):
                row = model.run("first", {"refs": refs, "pulls": pulls})
                self.assertEqual(row["route"] or row["outcome"], expected)

    def test_every_active_binary_observation_alone_can_stop_its_route(self):
        tested = set()
        for case in ("first", "resume", "reuse"):
            # The same ref name is required twice on reuse. Its first check stops the attempt.
            seen = set()
            for step in model.run(case, {})["trace"]:
                for name, value in step["observations"].items():
                    if value != "yes" or name in seen:
                        continue
                    seen.add(name)
                    tested.add(name)
                    for change in ("no", "unknown", "conflicting", "withdrawn"):
                        with self.subTest(case=case, name=name, change=change):
                            row = model.run(case, {name: change})
                            self.assertEqual(row["outcome"], "blocked" if change == "no" else "withheld")
                            self.assertEqual(stages(row)[-1], step["stage"])
                            last = row["trace"][-1]
                            if change == "no":
                                self.assertEqual(last["failures"], [name])
                            else:
                                self.assertEqual(last["gaps"], {name: change})
        self.assertEqual(tested, set(model.FIELDS) - {"refs", "pulls", "event"})

    def test_interrupted_attempt_does_not_establish_a_later_state(self):
        for case, stage in (("lost-ref-response", "ref_request"), ("lost-draft-response", "draft_request"),
                            ("drift", "response"), ("closed", "open_draft"), ("collision", "branch")):
            row = model.run(case, {})
            self.assertEqual(stages(row)[-1], stage)
            self.assertEqual(row["outcome"], "withheld" if case.startswith("lost-") else "blocked")
        self.assertEqual(model.run("resume", {"org_before_ref": "no"})["outcome"], "matching_response")
        self.assertEqual(model.run("reuse", {"branch_current": "unknown"})["outcome"], "reuse_candidate")
        self.assertEqual(model.run("reuse", {"consumer_current": "no"})["outcome"], "blocked")

    def test_no_mutation_or_missing_observation_default(self):
        original = model.DEFAULTS.copy()
        inputs = dict(reversed(list(original.items())))
        row = model.replay(inputs)
        self.assertEqual(row, model.replay(original))
        self.assertEqual(inputs, original)
        inputs.pop("tree_matches")
        self.assertEqual(row["inputs"], original)
        for bad in (inputs, dict(original, other="no"), dict(original, check_passed=True)):
            with self.assertRaises(ValueError):
                model.replay(bad)

    def test_cli_and_provenance(self):
        run = cli("--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, cli("--json").stdout)
        report = json.loads(run.stdout)
        self.assertTrue(report["provisional"] and report["simulated"])
        self.assertEqual(len(report["rows"]), 18)
        outcomes = {"matching_response": {"first", "resume"},
                    "reuse_candidate": {"reuse"},
                    "withheld": {"disputed", "lost-ref-response", "lost-draft-response", "unverified"},
                    "blocked": {"pull-request", "queue", "edit", "check-failed", "changed-output",
                                "moved-base", "collision", "branch-moved", "drift", "closed", "ambiguous"}}
        for outcome, cases in outcomes.items():
            self.assertEqual({row["case"] for row in report["rows"] if row["outcome"] == outcome}, cases)
        for row in report["rows"]:
            self.assertIsNone(row["actual_completion"])
            self.assertIsNone(row["authority"])
        text = cli("--case", "reuse", "--set", "open=no", "--set", "draft=conflicting")
        self.assertIn(b"blocked", text.stdout)
        self.assertIn(b"draft=conflicting", text.stdout)
        with patch.object(Path, "read_bytes", return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "source inventory"):
                model.report("first", {})

    def test_rejected_cli_requests(self):
        for args in (("--set", "base=no"), ("--case", "unseen"), ("--case", "resume", "--set", "refs=1"),
                     ("--case", "first", "--set", "base=no", "--set", "base=yes")):
            result = cli(*args)
            self.assertEqual((result.returncode, result.stdout), (2, b""))
