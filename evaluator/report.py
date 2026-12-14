"""Machine- and human-readable report serialization."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def write_reports(report: dict[str, Any], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "benchmark_report.json"
    markdown_path = output_dir / "benchmark_report.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    overall = report["overall"]
    score = "N/A" if overall["percent"] is None else f"{overall['percent']:.2f}%"
    run = report["run"]
    token_usage = run.get("token_usage") or {}
    cost = run.get("cost") or {}
    token_text = ", ".join(
        f"{name}={token_usage.get(name)}" for name in ("input", "output", "total")
        if token_usage.get(name) is not None
    ) or "unavailable"
    cost_text = (
        f"{cost['amount']} {cost.get('currency', '')} (pricing {cost.get('pricing_version') or 'unspecified'})"
        if cost.get("amount") is not None else "unavailable"
    )
    analysis_runtime = run.get("analysis_runtime_seconds") or {}
    runtime_text = ", ".join(f"{name}={seconds:.1f}s" for name, seconds in analysis_runtime.items()
                              if isinstance(seconds, (int, float))) or "unavailable"
    lines = [
        "# Benchmark evaluation report", "",
        f"- Case: `{report['case']['id']}` v{report['case']['version']}",
        f"- Circuit type: {report['case'].get('circuit_type') or 'unspecified'}",
        f"- Rubric: `{report['rubric']['id']}` v{report['rubric']['version']}",
        f"- Run: `{report['run'].get('run_id') or 'unknown'}`",
        f"- Model: `{report['run'].get('model') or 'unknown'}`",
        f"- Reasoning effort: `{run.get('reasoning_effort') or 'unavailable'}`",
        f"- Execution time: `{run.get('duration_seconds') if run.get('duration_seconds') is not None else 'unavailable'}` seconds",
        f"- Recorded simulator analysis runtimes: {runtime_text} (separate process durations; not an orchestration wall-clock total)",
        f"- Token usage: {token_text}",
        f"- Cost: {cost_text}",
        f"- Simulator: {run.get('simulator') or 'unavailable'} ({run.get('simulator_version') or 'version unavailable'})",
        f"- Evaluation status: **{report.get('evaluation_status', 'unknown')}**",
        f"- Task completion status: **{report.get('task_completion_status', 'unknown')}**",
        f"- Rubric outcome: **{report.get('rubric_outcome', 'unknown')}**",
        f"- Overall normalized score: **{score}**",
        f"- Hard gates: **{'PASS' if report['hard_gate_pass'] else 'FAIL / INCOMPLETE'}**", "",
        "## Stage scores", "",
        "| Stage | Weight | Status | Score | Pass rate | Checks (pass/total) | Contribution |", "|---|---:|---|---:|---:|---:|---:|",
    ]
    for stage in report["stages"]:
        value = "N/A" if stage["score"] is None else f"{stage['score'] * 100:.2f}%"
        contribution = "N/A" if stage["contribution"] is None else f"{stage['contribution'] * 100:.2f} pp"
        rate = "N/A" if stage.get("pass_rate") is None else f"{stage['pass_rate'] * 100:.1f}%"
        passed = stage.get("check_counts", {}).get("PASS", 0)
        lines.append(f"| {stage['id']} | {stage['weight'] * 100:.1f}% | {stage['status']} | {value} | {rate} | {passed}/{stage.get('applicable_checks', 0)} | {contribution} |")
    lines.extend(["", "## Subweight scores", "", "| Stage / factor | Subweight | Status | Score |", "|---|---:|---|---:|"])
    for stage in report["stages"]:
        for factor in stage["factors"]:
            value = "N/A" if factor["score"] is None else f"{factor['score'] * 100:.2f}%"
            lines.append(f"| {stage['id']} / {factor['id']} | {factor['weight'] * 100:.1f}% | {factor['status']} | {value} |")
    lines.extend(["", "## Hard gates", "", "| Gate | Status | Reason |", "|---|---|---|"])
    for gate in report["hard_gates"]:
        lines.append(f"| {gate['id']} | {gate['status']} | {gate['reason']} |")
    lines.extend(["", "## Checks and evidence", "", "| Check | Stage / factor | Status | Expected | Actual | Reason | Evidence |", "|---|---|---|---|---|---|---|"])
    for check in report["checks"]:
        evidence = ", ".join(f"`{item}`" for item in check["evidence"]) or "—"
        reason = check["reason"].replace("|", "\\|")
        expected = json.dumps(check["expected"], ensure_ascii=False) if check.get("expected") is not None else "—"
        actual = json.dumps(check["observed"], ensure_ascii=False) if check.get("observed") is not None else "—"
        lines.append(f"| {check['id']} | {check['stage']} / {check['factor']} | {check['status']} | {expected.replace('|', '\\|')} | {actual.replace('|', '\\|')} | {reason} | {evidence} |")
    coverage = report.get("evaluation_coverage", {})
    lines.extend(["", "## Evaluation coverage", "",
                  f"- Applicable checks: {coverage.get('applicable_checks', 0)} / {coverage.get('total_checks', 0)} ({coverage.get('check_coverage_rate', 0) * 100:.1f}%).",
                  f"- Rubric stage weight scored: {coverage.get('evaluated_stage_weight', 0) * 100:.1f}% of the full rubric; N/A stages are excluded and the overall score is normalized over scored stage weights."])
    references = report.get("case", {}).get("references", [])
    if references:
        lines.extend(["", "## Independent reference sources", ""])
        for reference in references:
            title = reference.get("title", reference.get("id", "reference"))
            url = reference.get("url")
            citation = f"[{title}]({url})" if url else title
            pages = reference.get("pages")
            page_text = f" (pp. {', '.join(map(str, pages))})" if pages else ""
            lines.append(f"- {citation}{page_text}.")
    if report.get("limitations"):
        lines.extend(["", "## Blockers / limitations", ""])
        lines.extend(f"- {item}" for item in report["limitations"])
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, markdown_path
