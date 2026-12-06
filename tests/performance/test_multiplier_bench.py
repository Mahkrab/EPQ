"""Policy evidence permits changed trajectories, but rejects changed work or repeats."""
import json
from pathlib import Path
import tempfile
import unittest

from tools.performance.multiplier_bench import report


class MultiplierEvidenceTests(unittest.TestCase):
    def fixture(self, root: Path) -> None:
        variants = {v: {"command": [v], "expected": {"source_sha256": v, "multiplier_accumulation": v}}
                    for v in ("control", "candidate")}
        (root / "plan.json").write_text(json.dumps({"pairs": 2, "cases": [{
            "name": "fixture", "timed_steps": 2, "expected": {"particles": 33}, "variants": variants,
        }]}))
        for pair in range(2):
            for v, scale, state in [("control", 2, "a"), ("candidate", 1, "b")]:
                prefix = root / f"fixture-{pair}-{v}"
                prefix.with_suffix(".receipt.json").write_text(json.dumps({"returncode": 0, "timed_out": False, "command": [v]}))
                prefix.with_suffix(".stdout").write_text(json.dumps({
                    "particles": 33, "source_sha256": v, "multiplier_accumulation": v,
                    "steps_s": [0.002 * scale, 0.004 * scale], "stage_times": [None, None],
                    "accepted_state_sha256": state * 64, "diagnostics_sha256": state * 64,
                }))

    def test_known_ratio_allows_distinct_repeatable_policies(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            row, = report(root)
            self.assertEqual(row["paired_ratios"], [2.0, 2.0])
            self.assertEqual(row["control_median_ms"], 6.0)
            self.assertEqual(row["candidate_median_ms"], 3.0)

    def test_changed_work_policy_identity_clocks_or_repeated_state_is_rejected(self) -> None:
        for field, value in [("particles", 34), ("multiplier_accumulation", "wrong"),
                             ("source_sha256", "wrong"), ("steps_s", [0.0, 0.1]),
                             ("accepted_state_sha256", "c" * 64),
                             ("diagnostics_sha256", "c" * 64), ("stage_times", [{"jacobi_s": 1.0}])]:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.fixture(root)
                path = root / "fixture-1-candidate.stdout"
                row = json.loads(path.read_text())
                row[field] = value
                path.write_text(json.dumps(row))
                with self.assertRaises(ValueError):
                    report(root)

    def test_failed_timed_out_or_missing_sample_is_rejected(self) -> None:
        for receipt in ({"returncode": 99, "timed_out": False}, {"returncode": 0, "timed_out": True},
                        {"returncode": 0, "timed_out": False, "command": ["different"]}):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.fixture(root)
                path = root / "fixture-0-candidate.receipt.json"
                path.write_text(json.dumps(receipt))
                with self.assertRaises(ValueError):
                    report(root)
                path.unlink()
                with self.assertRaises(FileNotFoundError):
                    report(root)


if __name__ == "__main__":
    unittest.main()
