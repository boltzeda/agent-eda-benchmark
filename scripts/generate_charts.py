#!/usr/bin/env python3
"""Render benchmark charts from committed evaluator reports.

Reads results/<circuit>/<model>/<run>/evaluation/benchmark_report.json and
writes light-mode SVG charts to charts/. Every drawn number comes from the
evaluator output; nothing is hand-entered.

Palette (reference dataviz palette, light surface #ffffff):
  single hue   #257de0  evaluated stage scores / scored rubric weight
  neutral      #b9b9b9  not-evaluated (absence; always text-labelled)
  status good  #0aac23  PASS segments (in-segment icon + label, never color alone)
  status crit  #dc3c3d  FAIL segments (in-segment icon + label, never color alone)
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = ROOT / "charts"

INK, INK2 = "#191919", "#666666"
GRID, BASE, SURF = "#e7e7e7", "#c2c2c2", "#ffffff"
BLUE, NEUTRAL, GOOD, CRIT = "#257de0", "#b9b9b9", "#0aac23", "#dc3c3d"

PRETTY = {
    "electronics_reasoning": "Electronics reasoning",
    "datasheet_grounding": "Datasheet grounding",
    "component_selection": "Component selection",
    "symbols_and_footprints": "Symbols & footprints",
    "schematic_generation": "Schematic generation",
    "design_review": "Design review",
    "eco": "ECO",
    "placement_and_routing": "Placement & routing",
    "end_to_end_board": "End-to-end board",
    "bring_up_and_debug": "Bring-up & debug",
}


def find_runs():
    return sorted(RESULTS.glob("*/*/*/evaluation/benchmark_report.json"))


def style_ax(ax):
    ax.set_facecolor(SURF)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(colors=INK2, labelsize=10, length=0)
    ax.set_axisbelow(True)


def figure(w_in=8.8, h_in=4.4):
    fig = plt.figure(figsize=(w_in, h_in), dpi=100, facecolor=SURF)
    return fig


def title(fig, text, subtitle=None):
    fig.text(0.01, 0.97, text, color=INK, fontsize=13, fontweight="bold", va="top")
    if subtitle:
        fig.text(0.01, 0.905, subtitle, color=INK2, fontsize=10, va="top")


def chart_weights(report: dict, path: Path):
    stages = sorted(report["stages"], key=lambda s: -s["weight"])
    names = [PRETTY.get(s["id"], s["id"]) for s in stages][::-1]
    weights = [s["weight"] * 100 for s in stages][::-1]

    fig = figure(8.8, 4.6)
    ax = fig.add_axes((0.30, 0.13, 0.66, 0.70))
    style_ax(ax)
    ax.barh(names, weights, height=0.58, color=BLUE, zorder=3)
    for y, w in enumerate(weights):
        ax.text(w + 0.3, y, f"{w:.0f}%", va="center", ha="left",
                color=INK, fontsize=10)
    ax.set_xlim(0, 20)
    ax.set_xticks(range(0, 21, 5))
    ax.set_xticklabels([f"{v}%" for v in range(0, 21, 5)])
    ax.xaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    title(fig, "Agent-EDA rubric — stage weights (v1.0.0)",
          "Weights sum to 100%; each stage is itself subdivided into scored factors")
    fig.savefig(path, format="svg")
    plt.close(fig)


def chart_stage_scores(report: dict, circuit: str, path: Path):
    stages = report["stages"]
    names = [PRETTY.get(s["id"], s["id"]) for s in stages][::-1]
    ys = range(len(stages))

    fig = figure(8.8, 4.8)
    ax = fig.add_axes((0.26, 0.12, 0.68, 0.72))
    style_ax(ax)
    for y, stage in zip(ys, stages[::-1]):
        if stage["score"] is None:
            ax.text(1.2, y, "not evaluated", va="center", ha="left",
                    color=INK2, fontsize=10, style="italic")
        else:
            pct = stage["score"] * 100
            ax.barh(y, pct, height=0.58, color=BLUE, zorder=3)
            suffix = "" if stage["status"] == "PASS" else f"  ({stage['status']})"
            ax.text(pct + 1.5, y, f"{pct:.0f}{suffix}", va="center", ha="left",
                    color=INK, fontsize=10)
    ax.set_yticks(list(ys), names)
    ax.set_xlim(0, 112)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xticklabels([f"{v}%" for v in range(0, 101, 20)])
    ax.xaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    ov = report["overall"]["percent"]
    w = report["evaluation_coverage"]["evaluated_stage_weight"]
    title(fig, f"{circuit} — stage scores ({report['run']['run_id']})",
          f"Overall {ov:.2f}%, normalized over evaluated stage weight ({w * 100:.0f}% of the rubric).\n"
          "“Not evaluated” = explicit N/A in this schematic-only run — excluded from the denominator; "
          "not a zero.")
    fig.savefig(path, format="svg")
    plt.close(fig)


def chart_coverage(report: dict, circuit: str, path: Path):
    counts = report["check_status_counts"]
    total = report["evaluation_coverage"]["total_checks"]
    weight = report["evaluation_coverage"]["evaluated_stage_weight"]

    fig = figure(8.8, 3.1)
    ax = fig.add_axes((0.02, 0.14, 0.96, 0.56))
    style_ax(ax)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["bottom"].set_visible(False)

    def stack(y, segments, vmax, height=0.5):
        left = 0.0
        for value, color, label, dark_text in segments:
            ax.barh(y, value, left=left, height=height, color=color,
                    edgecolor=SURF, linewidth=2, zorder=3)
            if label and value / vmax >= 0.08:
                ax.text(left + value / 2, y, label, va="center", ha="center",
                        fontsize=10, fontweight="bold",
                        color=INK if dark_text else "#ffffff", zorder=4)
            left += value

    stack(1.0, [(counts.get("PASS", 0), GOOD, f"✓ {counts.get('PASS', 0)}", False),
                (counts.get("FAIL", 0), CRIT, None, False),
                (counts.get("N/A", 0), NEUTRAL, f"{counts.get('N/A', 0)} not evaluated", True)],
          vmax=total)
    stack(0.0, [(weight * 100, BLUE, f"{weight * 100:.0f}% scored", False),
                ((1 - weight) * 100, NEUTRAL, f"{(1 - weight) * 100:.0f}% not evaluated", True)],
          vmax=100)

    ax.text(0, 1.42, f"Check outcomes ({report['evaluation_coverage']['applicable_checks']}"
            f" of {total} applicable)", color=INK2, fontsize=10)
    ax.text(0, 0.42, f"Rubric stage weight scored (of 100%)", color=INK2, fontsize=10)
    ax.annotate(f"✗ FAIL {counts.get('FAIL', 0)}",
                xy=(counts.get("PASS", 0) + counts.get("FAIL", 0) / 2, 1.28),
                xytext=(counts.get("PASS", 0) + counts.get("FAIL", 0) / 2 + 1.5, 1.38),
                color=INK, fontsize=10, ha="left",
                arrowprops=dict(arrowstyle="-", color=BASE, lw=1.0))
    ax.set_xlim(0, total)
    ax.set_ylim(-0.45, 1.75)

    title(fig, f"{circuit} — evaluation coverage",
          "PASS/FAIL/not-evaluated counts over all configured case checks; "
          "status labels carry the meaning, color does not")
    fig.savefig(path, format="svg")
    plt.close(fig)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    runs = find_runs()
    if not runs:
        print("no benchmark_report.json found under results/")
        return 1
    for rep_path in runs:
        report = json.loads(rep_path.read_text(encoding="utf-8"))
        circuit = report["case"]["id"]
        chart_weights(report, OUT / "rubric_weights.svg")
        chart_stage_scores(report, circuit, OUT / f"{circuit}_stage_scores.svg")
        chart_coverage(report, circuit, OUT / f"{circuit}_coverage.svg")
        print(f"charts written for {circuit} ({report['run']['run_id']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
