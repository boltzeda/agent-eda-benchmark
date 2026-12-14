#!/usr/bin/env python3
"""Rebuild results/LEADERBOARD.md from committed evaluator reports.

Scans results/<circuit>/<model>/<run>/evaluation/benchmark_report.json (plus the
sibling run.json) and regenerates the leaderboard tables. Every number is read
from the evaluator output — nothing is hand-entered, and unavailable metadata
(model, tokens, cost, wall-clock) is printed as "not recorded", never inferred.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = RESULTS / "LEADERBOARD.md"
ANNOTATIONS_PATH = RESULTS / "run_annotations.yaml"

NR = "not recorded"
ANNOTATION_MARK = "†"  # †

STAGES = [
    "electronics_reasoning", "datasheet_grounding", "component_selection",
    "symbols_and_footprints", "schematic_generation", "design_review", "eco",
    "placement_and_routing", "end_to_end_board", "bring_up_and_debug",
]
STAGE_HEAD = ["Reason", "Datasheet", "Comp. sel.", "Sym/FP", "Schematic",
              "Review", "ECO", "P&R", "Board", "Bring-up"]


def not_recorded(value):
    return value if value not in (None, "") else NR


def load_annotations() -> dict:
    """Post-hoc maintainer annotations from results/run_annotations.yaml.

    Annotations can only label metadata the run artifacts left unrecorded;
    they never set or alter scores."""
    if not ANNOTATIONS_PATH.is_file():
        return {}
    data = yaml.safe_load(ANNOTATIONS_PATH.read_text(encoding="utf-8")) or {}
    return data.get("annotations", {})


def load_rows():
    annotations = load_annotations()
    rows = []
    for rep_path in sorted(RESULTS.glob("*/*/*/evaluation/benchmark_report.json")):
        run_dir = rep_path.parents[1]
        report = json.loads(rep_path.read_text(encoding="utf-8"))
        run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
        cov = report["evaluation_coverage"]
        counts = report["check_status_counts"]
        gates = report["hard_gates"]
        passed_gates = [g["id"] for g in gates if g["status"] == "PASS"]
        stage_cells = []
        for stage_id in STAGES:
            stage = next((s for s in report["stages"] if s["id"] == stage_id), None)
            stage_cells.append("—" if stage is None or stage["score"] is None
                               else f"[{stage['score'] * 100:.0f}][{stage['status'][0]}]")

        tokens = run.get("token_usage") or {}
        cost = run.get("cost") or {}
        simtimes = run.get("analysis_runtime_seconds") or {}
        exec_time = not_recorded(
            f"{run.get('duration_seconds'):.1f} s" if run.get("duration_seconds") else None)
        if simtimes:
            sim_note = " (sim analyses: " + " + ".join(f"{v:.1f}" for v in simtimes.values()) + " s)"
        else:
            sim_note = ""

        row = {
            "circuit": report["case"]["id"],
            "case_version": report["case"]["version"],
            "run_id": run.get("run_id") or report["run"]["run_id"],
            "model": not_recorded(report["run"].get("model")),
            "effort": not_recorded(report["run"].get("reasoning_effort")),
            "stage_cells": stage_cells,
            "weighted": (f"{report['overall']['weighted_points_before_normalization'] * 100:.2f} pp"
                         if report["overall"]["weighted_points_before_normalization"] is not None else "—"),
            "normalized": (f"{report['overall']['percent']:.2f}%"
                           if report["overall"]["percent"] is not None else "—"),
            "coverage_weight": f"{cov['evaluated_stage_weight'] * 100:.0f}%",
            "coverage_checks": f"{cov['applicable_checks']}/{cov['total_checks']}",
            "gate_status": (f"**PASS {len(passed_gates)}/{len(gates)}**" if report["hard_gate_pass"]
                            else f"FAIL {len(passed_gates)}/{len(gates)}"),
            "passed_gates": " · ".join(passed_gates) if passed_gates else "—",
            "pass_n": counts.get("PASS", 0),
            "fail_n": counts.get("FAIL", 0),
            "na_n": counts.get("N/A", 0),
            "unv_n": counts.get("UNVERIFIED", 0) + counts.get("NOT_STARTED", 0),
            "completion": report["task_completion_status"],
            "tokens": (f"{tokens.get('input')}/{tokens.get('output')}/{tokens.get('total')}"
                       if tokens.get("total") is not None else NR),
            "cost": (f"{cost['amount']:.4f} USD" if cost.get("amount") is not None else NR),
            "exec_time": exec_time + sim_note,
            "simulator": not_recorded(run.get("simulator")),
            "sim_version": not_recorded(run.get("simulator_version")),
            "link": f"[run report]({run_dir.name}/README.md)",
            "dir": str(run_dir.relative_to(RESULTS)),
        }
        annotation = annotations.get(row["run_id"]) or {}
        if annotation.get("model"):
            row["model"] = f"{annotation['model']} {ANNOTATION_MARK}"
            row["annotated_model"] = True
        rows.append(row)
    return rows


def main() -> int:
    rows = load_rows()
    lines = [
        "<!-- generated by scripts/build_leaderboard.py — do not edit by hand -->",
        "# Benchmark leaderboard",
        "",
        f"Published runs: **{len(rows)}**. Regenerate with `python3 scripts/build_leaderboard.py`.",
        "",
        "> **Scope notice.** Scores are published only for stages validated in the run. "
        "`—` marks a stage that is *not evaluated* (explicitly N/A in the case, e.g. this is a "
        "schematic-only benchmark): it is excluded from the denominator, and the normalized score "
        "is computed over evaluated stage weight only. A schematic-level score is **not** an "
        "end-to-end PCB performance claim.",
        "",
        "Status letters next to stage scores: `[70][F]` = 70, factor status FAIL; "
        "`[100][P]` = 100, PASS.",
        "",
        "## A. Stage scores and overall",
        "",
        "| Circuit (case v) | Run / model | " + " | ".join(STAGE_HEAD) +
        " | Weighted | Normalized | Coverage (weight · checks) |",
        "|---|---| " + " | ".join(["---:"] * len(STAGE_HEAD)) + " | ---: | ---: | --- |",
    ]
    for r in rows:
        cells = " | ".join(r["stage_cells"])
        lines.append(
            f"| {r['circuit']} (v{r['case_version']}) | {r['run_id']}<br>model: {r['model']} "
            f"| {cells} | {r['weighted']} | **{r['normalized']}** "
            f"| {r['coverage_weight']} · {r['coverage_checks']} |")

    lines += [
        "",
        "## B. Hard gates and validation checks",
        "",
        "| Circuit | Run | Hard gates | Gates passed | Passed checks | Failed checks | N/A | Unver./not started | Task completion | Report |",
        "|---|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['circuit']} | {r['run_id']} | {r['gate_status']} | {r['passed_gates']} "
            f"| {r['pass_n']} | {r['fail_n']} | {r['na_n']} | {r['unv_n']} "
            f"| `{r['completion']}` | {r['link']} |")

    lines += [
        "",
        "## C. Execution metadata",
        "",
        "| Circuit | Run | Model | Reasoning effort | Tokens (in/out/total) | Cost | Execution time | Simulator |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['circuit']} | {r['run_id']} | {r['model']} | {r['effort']} | {r['tokens']} "
            f"| {r['cost']} | {r['exec_time']} | {r['simulator']} — {r['sim_version']} |")

    if any(r.get("annotated_model") for r in rows):
        lines += [
            "",
            f"`{ANNOTATION_MARK}` Model identity is a **post-hoc maintainer annotation**, not "
            "machine-recorded evidence — the run manifest (`run.json`) records `model: null`. "
            "Annotations live in [`run_annotations.yaml`](run_annotations.yaml), always carry this "
            "marker, and never affect scores.",
        ]

    lines += [
        "",
        "---",
        "",
        f"Per-run evidence lives at `results/<circuit>/<model>/<run_id>/`. "
        f"Directories published: {'; '.join(sorted({r['dir'] for r in rows}))}.",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT} ({len(rows)} run row(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
