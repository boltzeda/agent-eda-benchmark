"""Load cases and calculate evidence-backed stage and overall scores."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from .adapters import evaluate_check
from .models import CheckResult, Status


class EvaluationError(ValueError):
    """Invalid rubric, case, run manifest, or unavailable ground truth."""


def _yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise EvaluationError(f"Could not load YAML {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise EvaluationError(f"YAML root must be a mapping: {path}")
    return data


def load_rubric(path: Path) -> dict[str, Any]:
    rubric = _yaml(path)
    stages = rubric.get("stages")
    if not isinstance(stages, dict) or not stages:
        raise EvaluationError("Rubric must define stages.")
    stage_total = sum(float(stage["weight"]) for stage in stages.values())
    if abs(stage_total - 1.0) > 1e-9:
        raise EvaluationError(f"Stage weights must total 1.0, got {stage_total:.8f}.")
    for stage_id, stage in stages.items():
        factors = stage.get("factors")
        if not isinstance(factors, dict) or not factors:
            raise EvaluationError(f"Stage {stage_id} must define factors.")
        total = sum(float(value) for value in factors.values())
        if abs(total - 1.0) > 1e-9:
            raise EvaluationError(f"Subweights for {stage_id} must total 1.0, got {total:.8f}.")
    return rubric


def _safe_artifact(run_dir: Path, entry: Any) -> Path | None:
    if entry is None:
        return None
    if isinstance(entry, dict):
        if entry.get("status") == "N/A":
            return None
        entry = entry.get("path")
    if not isinstance(entry, str) or not entry:
        return None
    path = (run_dir / entry).resolve()
    if not path.is_relative_to(run_dir.resolve()):
        raise EvaluationError(f"Artifact path escapes run directory: {entry}")
    return path


def _gate_results(case: dict[str, Any], checks: list[CheckResult]) -> list[dict[str, Any]]:
    by_id = {check.id: check for check in checks}
    gates = []
    for gate in case.get("hard_gates", []):
        linked = [by_id[check_id] for check_id in gate.get("check_ids", []) if check_id in by_id]
        if not linked:
            status = Status.NOT_STARTED
            reason = "No configured check evidence is linked to this hard gate."
        elif all(check.status is Status.NA for check in linked):
            status, reason = Status.NA, "All linked checks are explicitly not applicable."
        elif any(check.status is Status.FAIL for check in linked):
            status, reason = Status.FAIL, "One or more linked checks failed."
        elif any(check.status is Status.NOT_STARTED for check in linked):
            status, reason = Status.NOT_STARTED, "One or more linked checks were not started."
        elif any(check.status is Status.UNVERIFIED for check in linked):
            status, reason = Status.UNVERIFIED, "One or more linked checks could not be verified."
        else:
            status, reason = Status.PASS, "All linked checks passed."
        gates.append({"id": gate["id"], "status": status.value, "reason": reason,
                      "check_ids": [check.id for check in linked]})
    return gates


def evaluate_run(run_dir: Path, case_path: Path, rubric_path: Path) -> dict[str, Any]:
    """Evaluate a run directory with frozen, independent case references."""
    run_dir = run_dir.expanduser().resolve()
    if not run_dir.is_dir():
        raise EvaluationError(f"Run directory not found: {run_dir}")
    manifest_path = run_dir / "run.json"
    if not manifest_path.is_file():
        raise EvaluationError(f"Run contract file not found: {manifest_path}")
    try:
        run = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvaluationError(f"Could not read run contract: {exc}") from exc
    if run.get("run_schema_version") != 1:
        raise EvaluationError("run.json must set run_schema_version: 1.")
    case, rubric = _yaml(case_path), load_rubric(rubric_path)
    if case.get("status") != "ready":
        blockers = "; ".join(case.get("blockers", [])) or "case ground truth is not marked ready"
        raise EvaluationError(f"Case {case.get('case_id')} is not scoreable: {blockers}")
    if not case.get("hard_gates"):
        raise EvaluationError("A scoreable case must define its applicable hard gates explicitly.")
    if run.get("case_id") != case.get("case_id"):
        raise EvaluationError("Run case_id does not match the selected case.")
    artifacts = run.get("artifacts", {})
    checks: list[CheckResult] = []
    for check in case.get("checks", []):
        if check.get("stage") not in rubric["stages"]:
            raise EvaluationError(f"Check {check.get('id')} names an unknown stage.")
        if check.get("factor") not in rubric["stages"][check["stage"]]["factors"]:
            raise EvaluationError(f"Check {check.get('id')} names an unknown stage factor.")
        artifact_entry = artifacts.get(check.get("artifact"))
        if isinstance(artifact_entry, dict) and artifact_entry.get("status") == "N/A":
            checks.append(CheckResult(
                check["id"], check["stage"], check["factor"], Status.NA, None,
                str(artifact_entry.get("reason") or "Run manifest marks this artifact not applicable."),
            ))
            continue
        artifact = _safe_artifact(run_dir, artifact_entry)
        checks.append(evaluate_check(check, artifact, run_dir))

    checks_by_factor: dict[tuple[str, str], list[CheckResult]] = defaultdict(list)
    for check in checks:
        checks_by_factor[(check.stage, check.factor)].append(check)

    stage_results = []
    weighted_total = 0.0
    evaluated_weight = 0.0
    for stage_id, stage in rubric["stages"].items():
        factor_results = []
        available_factor_weight = 0.0
        stage_value = 0.0
        stage_check_list: list[CheckResult] = []
        for factor_id, factor_weight in stage["factors"].items():
            factor_checks = checks_by_factor.get((stage_id, factor_id), [])
            if not factor_checks:
                factor_checks = [CheckResult(
                    f"{stage_id}.{factor_id}.missing_check", stage_id, factor_id,
                    Status.NOT_STARTED, 0.0,
                    "Rubric factor has no case check; add a reference-backed check or mark it N/A explicitly.",
                )]
            stage_check_list.extend(factor_checks)
            applicable = [result for result in factor_checks if result.status is not Status.NA]
            if not applicable:
                factor_results.append({"id": factor_id, "weight": float(factor_weight),
                                       "status": Status.NA.value, "score": None,
                                       "checks": [item.id for item in factor_checks]})
                continue
            factor_score = sum(float(result.score or 0.0) for result in applicable) / len(applicable)
            available_factor_weight += float(factor_weight)
            stage_value += factor_score * float(factor_weight)
            if any(item.status is Status.FAIL for item in applicable):
                factor_status = Status.FAIL
            elif any(item.status is Status.NOT_STARTED for item in applicable):
                factor_status = Status.NOT_STARTED
            elif any(item.status is Status.UNVERIFIED for item in applicable):
                factor_status = Status.UNVERIFIED
            else:
                factor_status = Status.PASS
            factor_results.append({"id": factor_id, "weight": float(factor_weight),
                                   "status": factor_status.value, "score": factor_score,
                                   "checks": [item.id for item in factor_checks]})
        if available_factor_weight == 0:
            stage_score, contribution, stage_status = None, None, Status.NA
        else:
            stage_score = stage_value / available_factor_weight
            contribution = stage_score * float(stage["weight"])
            weighted_total += contribution
            evaluated_weight += float(stage["weight"])
            active = [r for r in stage_check_list if r.status is not Status.NA]
            if any(r.status is Status.FAIL for r in active):
                stage_status = Status.FAIL
            elif any(r.status is Status.NOT_STARTED for r in active):
                stage_status = Status.NOT_STARTED
            elif any(r.status is Status.UNVERIFIED for r in active):
                stage_status = Status.UNVERIFIED
            else:
                stage_status = Status.PASS
        stage_results.append({
            "id": stage_id, "weight": float(stage["weight"]), "status": stage_status.value,
            "score": stage_score, "contribution": contribution, "factors": factor_results,
        })

    gates = _gate_results(case, checks)
    overall = weighted_total / evaluated_weight if evaluated_weight else None
    check_statuses = [item.status for item in checks]
    included = [status for status in check_statuses if status is not Status.NA]
    counts = {status.value: sum(item is status for item in check_statuses)
              for status in Status}
    for stage in stage_results:
        stage_checks = [item for item in checks if item.stage == stage["id"]]
        stage_applicable = [item for item in stage_checks if item.status is not Status.NA]
        stage["check_counts"] = {status.value: sum(item.status is status for item in stage_checks)
                                 for status in Status}
        stage["pass_rate"] = (sum(item.status is Status.PASS for item in stage_applicable) / len(stage_applicable)
                              if stage_applicable else None)
        stage["applicable_checks"] = len(stage_applicable)
        stage["total_checks"] = len(stage_checks)
    failed = any(status is Status.FAIL for status in included)
    unverified = any(status in {Status.UNVERIFIED, Status.NOT_STARTED} for status in included)
    hard_gate_pass = bool(gates) and any(g["status"] == Status.PASS.value for g in gates) \
        and all(g["status"] in {Status.PASS.value, Status.NA.value} for g in gates)
    completion = ("COMPLETE_WITH_RUBRIC_FAILURES" if hard_gate_pass and failed else
                  "COMPLETE_WITH_UNVERIFIED_CHECKS" if hard_gate_pass and unverified else
                  "COMPLETE" if hard_gate_pass else "INCOMPLETE_HARD_GATE_FAILURE")
    report = {
        "report_schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "case": {"id": case["case_id"], "version": case["case_version"],
                 "circuit_type": case.get("circuit_type"),
                 "references": case.get("references", [])},
        "rubric": {"id": rubric["rubric_id"], "version": rubric["rubric_version"]},
        "run": {key: run.get(key) for key in (
            "run_id", "model", "reasoning_effort", "started_at", "finished_at",
            "duration_seconds", "token_usage", "cost", "source", "revision",
            "simulator", "simulator_version", "simulator_sha256", "simulator_model_sha256",
            "analysis_runtime_seconds",
        )},
        "overall": {"score": overall, "percent": overall * 100 if overall is not None else None,
                    "evaluated_stage_weight": evaluated_weight,
                    "weighted_points_before_normalization": weighted_total},
        "hard_gates": gates,
        "hard_gate_pass": hard_gate_pass,
        "evaluation_status": "COMPLETED",
        "task_completion_status": completion,
        "rubric_outcome": "FAILS_PRESENT" if failed else "UNVERIFIED_CHECKS_PRESENT" if unverified else "ALL_APPLICABLE_CHECKS_PASS",
        "evaluation_coverage": {"applicable_checks": len(included), "total_checks": len(checks),
                                "check_coverage_rate": len(included) / len(checks) if checks else 0.0,
                                "evaluated_stage_weight": evaluated_weight,
                                "full_rubric_weight_covered": evaluated_weight},
        "check_status_counts": counts,
        "stages": stage_results,
        "checks": [
            {"id": c.id, "stage": c.stage, "factor": c.factor, "status": c.status.value,
             "score": c.score, "reason": c.reason, "evidence": c.evidence,
             "observed": c.observed, "expected": c.expected}
            for c in checks
        ],
        "limitations": case.get("blockers", case.get("limitations", [])),
    }
    return report
