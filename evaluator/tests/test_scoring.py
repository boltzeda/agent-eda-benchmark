from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import yaml

from evaluator.adapters import evaluate_check
from evaluator.cli import main as cli_main
from evaluator.models import Status
from evaluator.scoring import EvaluationError, evaluate_run, load_rubric


ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "rubrics/agent_eda_v1.yaml"
CASE = ROOT / "cases/synthetic_smoke_v1/case.yaml"
FIXTURE = Path(__file__).parent / "fixtures/synthetic_smoke_run"


class ScoreTests(unittest.TestCase):
    def test_rubric_weights_sum_to_one(self):
        rubric = load_rubric(PROFILE)
        self.assertAlmostEqual(sum(stage["weight"] for stage in rubric["stages"].values()), 1.0)
        for stage in rubric["stages"].values():
            self.assertAlmostEqual(sum(stage["factors"].values()), 1.0)

    def test_synthetic_run_has_known_stage_and_overall_scores(self):
        report = evaluate_run(FIXTURE, CASE, PROFILE)
        expected = {
            "electronics_reasoning": 0.8,
            "datasheet_grounding": 0.7,
            "component_selection": 0.7,
            "symbols_and_footprints": 1.0,
            "schematic_generation": 0.7,
            "design_review": 0.5,
            "eco": 0.7,
            "placement_and_routing": 0.5,
            "end_to_end_board": 1.0,
            "bring_up_and_debug": 0.8,
        }
        actual = {stage["id"]: stage["score"] for stage in report["stages"]}
        self.assertEqual(set(expected), set(actual))
        for stage, score in expected.items():
            self.assertAlmostEqual(actual[stage], score, msg=stage)
        self.assertAlmostEqual(report["overall"]["score"], 0.723)
        self.assertFalse(report["hard_gate_pass"])
        statuses = {check["id"]: check["status"] for check in report["checks"]}
        self.assertEqual(statuses["sim_ok"], "FAIL")
        self.assertEqual(statuses["debug_retest"], "FAIL")

    def test_missing_artifact_is_not_silently_excluded(self):
        check = {"id": "missing", "stage": "eco", "factor": "requested_changes", "adapter": "json_field_checks"}
        result = evaluate_check(check, None, FIXTURE)
        self.assertEqual(result.status, Status.NOT_STARTED)
        self.assertEqual(result.score, 0.0)

    def test_declared_but_missing_required_artifact_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "not-there.json"
            check = {"id": "missing", "stage": "eco", "factor": "requested_changes", "adapter": "json_field_checks", "required": True}
            result = evaluate_check(check, path, Path(temp))
            self.assertEqual(result.status, Status.FAIL)

    def test_malformed_artifact_is_unverified(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            path.write_text("not json", encoding="utf-8")
            check = {"id": "bad", "stage": "eco", "factor": "requested_changes", "adapter": "json_field_checks", "expected": {"path": "x", "value": 1}}
            result = evaluate_check(check, path, Path(temp))
            self.assertEqual(result.status, Status.UNVERIFIED)

    def test_n_a_check_is_excluded_with_reason(self):
        check = {"id": "na", "stage": "eco", "factor": "requested_changes", "adapter": "json_field_checks", "status": "N/A", "reason": "No ECO requested in this case."}
        result = evaluate_check(check, None, FIXTURE)
        self.assertEqual(result.status, Status.NA)
        self.assertIsNone(result.score)

    def test_n_a_factor_is_renormalized_inside_its_stage(self):
        case_data = yaml.safe_load(CASE.read_text(encoding="utf-8"))
        next(check for check in case_data["checks"] if check["id"] == "numeric_assumptions")["status"] = "N/A"
        with tempfile.TemporaryDirectory() as temp:
            case_copy = Path(temp) / "case.yaml"
            case_copy.write_text(yaml.safe_dump(case_data), encoding="utf-8")
            report = evaluate_run(FIXTURE, case_copy, PROFILE)
        stage = next(item for item in report["stages"] if item["id"] == "electronics_reasoning")
        self.assertAlmostEqual(stage["score"], 7 / 9)

    def test_fully_n_a_stage_is_excluded_then_overall_is_renormalized(self):
        case_data = yaml.safe_load(CASE.read_text(encoding="utf-8"))
        for check in case_data["checks"]:
            if check["stage"] == "electronics_reasoning":
                check["status"] = "N/A"
        with tempfile.TemporaryDirectory() as temp:
            case_copy = Path(temp) / "case.yaml"
            case_copy.write_text(yaml.safe_dump(case_data), encoding="utf-8")
            report = evaluate_run(FIXTURE, case_copy, PROFILE)
        stage = next(item for item in report["stages"] if item["id"] == "electronics_reasoning")
        self.assertEqual(stage["status"], "N/A")
        self.assertAlmostEqual(report["overall"]["score"], 0.683 / 0.95)

    def test_pending_buck_case_cannot_be_scored(self):
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            (run / "run.json").write_text(json.dumps({"run_schema_version": 1, "case_id": "buck24v5v3a", "artifacts": {}}))
            # The published buck case is status: ready (cases/buck24v5v3a/); this test
            # keeps the contract that a not-yet-frozen case is refused, using an
            # inline pending case instead of the source tree's stale pending variant.
            pending = run / "pending_case.yaml"
            pending.write_text(yaml.safe_dump({
                "case_id": "buck24v5v3a", "case_version": "0.0.0",
                "status": "pending_reference_data",
                "blockers": ["expected connectivity, BOM and simulation references are not frozen"],
            }))
            with self.assertRaisesRegex(EvaluationError, "not scoreable"):
                evaluate_run(run, pending, PROFILE)

    def test_cli_writes_both_reports_even_when_a_hard_gate_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "reports"
            with redirect_stdout(StringIO()):
                result = cli_main([
                    "--run-dir", str(FIXTURE), "--case", str(CASE),
                    "--rubric", str(PROFILE), "--out-dir", str(output),
                ])
            self.assertEqual(result, 1)
            report_json = json.loads((output / "benchmark_report.json").read_text())
            self.assertAlmostEqual(report_json["overall"]["percent"], 72.3)
            self.assertTrue((output / "benchmark_report.md").is_file())


if __name__ == "__main__":
    unittest.main()
