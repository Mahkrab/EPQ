"""An invented speedup must not survive changed state, work or failed samples."""
import json
from pathlib import Path
import tempfile
import unittest

from tools.performance.spatial_layout_bench import report


class LayoutEvidenceTests(unittest.TestCase):
    def fixture(self, root: Path) -> None:
        (root / "plan.json").write_text(json.dumps({
            "cases": [{"name": "fixture"}], "pairs": 1,
            "sources": {"control": "control-source", "candidate": "candidate-source"},
        }))
        for variant, clocks in [("control", [0.004, 0.006]), ("candidate", [0.002, 0.003])]:
            prefix = root / f"fixture-0-{variant}"
            prefix.with_suffix(".receipt.json").write_text(json.dumps({"returncode": 0, "timed_out": False}))
            prefix.with_suffix(".stdout").write_text(json.dumps({
                "source_sha256": f"{variant}-source", "steps_s": clocks,
                "particles": 33, "solver_iterations": 8, "timestep_s": 1 / 240,
                "support_radius_m": 0.1, "warmup_steps": 5,
                "accepted_state_sha256": "same-state", "diagnostics_sha256": "same-diagnostics",
            }))

    def test_complete_exact_pair_has_independently_known_ratio(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            row, = report(root)
            self.assertEqual(row["control_ms"], 5.0)
            self.assertEqual(row["candidate_ms"], 2.5)
            self.assertEqual(row["paired_ratios"], [2.0])

    def test_changed_state_diagnostics_work_or_source_is_rejected(self) -> None:
        for field, value in [
            ("accepted_state_sha256", "different"), ("diagnostics_sha256", "different"),
            ("solver_iterations", 4), ("source_sha256", "wrong-source"),
            ("steps_s", [0.0]),
        ]:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.fixture(root)
                path = root / "fixture-0-candidate.stdout"
                row = json.loads(path.read_text())
                row[field] = value
                path.write_text(json.dumps(row))
                with self.assertRaises(ValueError):
                    report(root)

    def test_failed_or_incomplete_observation_cannot_claim_a_ratio(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            receipt = root / "fixture-0-candidate.receipt.json"
            receipt.write_text(json.dumps({"returncode": 99, "timed_out": False}))
            with self.assertRaises(ValueError):
                report(root)
            receipt.unlink()
            with self.assertRaises(FileNotFoundError):
                report(root)


if __name__ == "__main__":
    unittest.main()
