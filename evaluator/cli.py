"""Standalone evaluator CLI for Agent-EDA and external model artifacts."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .report import write_reports
from .scoring import EvaluationError, evaluate_run

ELECTRONICS_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RUBRIC = ELECTRONICS_ROOT / "benchmark" / "profiles" / "agent_eda_v1.yaml"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="eda-benchmark", description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path, help="Run directory containing run.json and artifacts")
    parser.add_argument("--case", required=True, type=Path, help="Frozen case ground-truth YAML")
    parser.add_argument("--rubric", type=Path, default=DEFAULT_RUBRIC, help="Rubric YAML")
    parser.add_argument("--out-dir", type=Path, help="Report directory (default: <run-dir>/evaluation)")
    args = parser.parse_args(argv)
    try:
        report = evaluate_run(args.run_dir, args.case, args.rubric)
        output = args.out_dir or args.run_dir / "evaluation"
        json_path, markdown_path = write_reports(report, output)
    except EvaluationError as exc:
        print(f"Evaluation error: {exc}", file=sys.stderr)
        return 2
    print(f"Overall: {report['overall']['percent']:.2f}%" if report["overall"]["percent"] is not None else "Overall: N/A")
    print(f"Hard gates: {'PASS' if report['hard_gate_pass'] else 'FAIL / INCOMPLETE'}")
    print(f"JSON report: {json_path}")
    print(f"Markdown report: {markdown_path}")
    return 0 if report["hard_gate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
