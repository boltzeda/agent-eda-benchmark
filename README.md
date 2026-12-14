# Agent-EDA Benchmark

An **independent, evidence-backed benchmark for agentic electronics design** — from
datasheet grounding and component selection through schematic generation, with a
staged roadmap toward PCB layout, end-to-end board deliverables, and physical
bring-up. Built and maintained by **BoltzPCB** as part of
[Agent-EDA](https://github.com/boltzeda/agent_eda).

Every published score is produced by the frozen-reference evaluator in
[`evaluator/`](evaluator/) from committed evidence files — no hand-entered numbers,
no fabricated metadata. Unavailable values are shown as *not recorded*, never inferred.

> ⚠️ **Scope notice.** Benchmark evaluation is currently validated **up to schematic
> generation only**. Published scores cover the stages that were actually evaluated;
> the remaining rubric stages are marked *not evaluated* and excluded from the score
> denominator. A schematic-level score is **not** an end-to-end PCB performance claim.

## At a glance

| | |
|---|---|
| Rubric | `agent_eda` v1.0.0 — 10 stages, 26 factors, sum of weights = 1.0 |
| Hard gates | Case-declared; every scoreable case must define them explicitly |
| Cases | `buck24v5v3a` v0.2.0 (ready) · `synthetic_smoke_v1` v1.0.0 (evaluator self-test fixture) |
| Published runs | 1 — `buck24v5v3a_agent_eda_20261203_001` |
| Headline result | **94.89%** normalized (44.60 pp over 47% of rubric weight) · hard gates **5/5 PASS** · checks 16 ✔ / 1 ✘ / 13 N/A |
| Evidence | Schematic (KiCad), BOM, netlist, ERC 0/0, ngspice-47 startup + steady-state + load-step transient with waveforms and plots |

## How a run is scored

The rubric decomposes electronics-design capability into ten weighted stages, each
subdivided into scored factors. Cases freeze independent expected values (net
connectivity, BOM values, datasheet facts, simulation envelopes) — the evaluator
never learns a reference from the candidate artifacts.

```mermaid
flowchart LR
  subgraph scored["Validated — scored in published runs (47% of rubric weight)"]
    direction LR
    R["Electronics reasoning<br>5%"] --> D["Datasheet grounding<br>8%"] --> C["Component selection<br>8%"] --> S["Symbols & footprints<br>8%"] --> G["Schematic generation<br>18%"]
  end
  subgraph pending["Defined in rubric — not evaluated yet (53%)"]
    direction LR
    V["Design review<br>10%"] --> E["ECO<br>5%"] --> P["Placement & routing<br>18%"] --> B["End-to-end board<br>15%"] --> U["Bring-up & debug<br>5%"]
  end
  G -. "future runs" .-> V
  classDef scored fill:#e8f1fd,stroke:#257de0,color:#191919;
  classDef pending fill:#f2f2f2,stroke:#9c9c9c,color:#666666,stroke-dasharray:4 3;
  class R,D,C,S,G scored
  class V,E,P,B,U pending
```

Scoring semantics in one line: `PASS = 1`, `FAIL / UNVERIFIED / NOT_STARTED = 0`
(still in the denominator), explicit `N/A` = excluded; stage scores are
subweight-weighted means, the overall score is the stage-weight-weighted mean
**normalized over evaluated stage weight only**. Full formulas, status taxonomy and
hard-gate semantics: [`METHODOLOGY.md`](METHODOLOGY.md).

## Leaderboard

Full tables (scores, gates, execution metadata):
[`results/LEADERBOARD.md`](results/LEADERBOARD.md) — regenerated from evaluator
reports by `scripts/build_leaderboard.py`.

| Circuit (case v) | Model | Scored stages | Weighted | Normalized | Coverage | Hard gates | Task status |
|---|---|---|---:|---:|---|---|---|
| `buck24v5v3a` (v0.2.0) | `gpt-luna-6.1` † | Reasoning 100 · Datasheet 70 · Comp. sel. 100 · Sym/FP 100 · Schematic 100 | 44.60 pp | **94.89%** | 47% wt · 17/30 checks | **PASS 5/5** | `COMPLETE_WITH_RUBRIC_FAILURES` |

`†` Maintainer annotation (2026-12-14), **not machine-recorded** — the run manifest has
`model: null`; see [`results/run_annotations.yaml`](results/run_annotations.yaml). Annotations never affect scores.

The single failed check is `datasheet_page_citations` (the run's claims artifact did
not carry explicit datasheet page numbers) — see the
[run report](results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001/README.md).

## Results browser

```
results/
└── buck24v5v3a/                                # circuit / case
    └── agent-eda/                              # model
        └── buck24v5v3a_agent_eda_20261203_001/ # run
            ├── README.md            ← annotated run report with evidence gallery
            ├── run.json             ← run contract v1 (metadata, artifact map, hashes)
            ├── input_manifest.json  ← sha256 of every file in the original run archive
            ├── evaluation/          ← frozen benchmark_report.json/.md + case/rubric snapshots
            ├── artifacts/           ← schematic, BOM, netlist, evidence JSONs, library audit
            ├── reports/             ← ERC, simulation, deliverables
            └── simulation/          ← netlists, logs, solver manifest, waveform plots
```

## Evidence highlights

Generated schematic (TPS5430DDA asynchronous buck, 24 V → 5 V @ 3 A) —
[PDF](results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001/artifacts/evidence/schematic.pdf)
· rendered preview (via `kicad-cli sch export svg` from the committed
`converter.kicad_sch`):

![schematic preview](charts/schematic_preview.svg)

| Startup transient | Steady-state output ripple |
|---|---|
| ![startup](results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001/simulation/plots/startup.png) | ![ripple](results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001/simulation/plots/steady_ripple.png) |

Charts: [rubric weights](charts/rubric_weights.svg) ·
[stage scores](charts/buck24v5v3a_stage_scores.svg) ·
[coverage](charts/buck24v5v3a_coverage.svg) — all rendered from `benchmark_report.json`
by `scripts/generate_charts.py`.

## Independence from PCBBench

These scores are **not the PCBBench official score** and are not produced by PCBBench
tooling. The cases, frozen references, acceptance limits, stage weights, status
semantics and normalization used here are defined independently in this repository
(rubric `agent_eda` v1.0.0). Where PCBBench is mentioned anywhere in these docs, it is
solely to state this distinction — no PCBBench number is reproduced, compared or claimed.

## Reproduce

```bash
python3 -m pip install -r evaluator/requirements.txt
cp -r results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001 /tmp/repro-run
python3 -m evaluator --run-dir /tmp/repro-run \
  --case cases/buck24v5v3a/case.yaml --rubric rubrics/agent_eda_v1.yaml
# → overall normalized score 94.89%, hard gates PASS (details: REPRODUCING.md)
```

Also in [`REPRODUCING.md`](REPRODUCING.md): evaluator test suite, leaderboard/chart
rebuild, sha256 integrity checks, and how to submit an external model run.

## Roadmap & license

Stage-enablement plan (design review → ECO → placement & routing → end-to-end board →
bring-up & debug): [`ROADMAP.md`](ROADMAP.md). Released under the
[MIT license](LICENSE).
