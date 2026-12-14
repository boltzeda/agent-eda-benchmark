# Benchmark roadmap

Current state: **schematic-stage evaluation is validated and published**; five of
ten rubric stages are scored in the published run. The rubric, evaluator, gate
machinery and reporting already cover all ten stages — the roadmap below is about
freezing ground-truth references and enabling evidence for the remaining stages,
**not** about changing scoring logic.

| # | Phase | Adds | Status |
|---|---|---|---|
| 1 | Schematic-stage benchmark | rubric v1.0.0, evaluator, `buck24v5v3a` case, first published run | **shipped** |
| 2 | Run instrumentation | record model identity, reasoning effort, token usage, cost and wall-clock in `run.json` at generation time | planned |
| 3 | Circuit family expansion | additional schematic-only cases (LDO, boost, flyback, analog front-end) with frozen references | planned |
| 4 | Design review stage | seeded issue/reference pairs for recall & precision scoring | planned |
| 5 | ECO stage | change-request tasks with unintended-change detection | planned |
| 6 | Placement & routing stage | layout cases with frozen DRC thresholds, via-quality and wire-length references; layout artifact contract | planned |
| 7 | End-to-end board stage | manufacturing deliverable cases (PCB, Gerbers, drill, CPL) with validity checks | planned |
| 8 | Bring-up & debug stage | fault-seeded debug tasks with root-cause / fix / retest references (simulation-emulated or hardware-in-the-loop) | planned |
| 9 | Multi-model matrix | external-model submissions under the same contract; per-model result directories | planned |
| 10 | Benchmark operations | CI running the evaluator suite + reproducibility checks on every change; repeat-run statistics | planned |

Principles for every phase:

- **Publish scores only for validated stages.** A stage appears on the leaderboard
  only once its case references are frozen and a run completes against them; until
  then it stays *not evaluated*.
- **No scoring-logic drift.** New stages arrive as new cases and evidence contracts;
  changes to the rubric itself would ship as a new `rubric_version` and re-baseline
  the leaderboard.
- **Scalable layout.** `results/<circuit>/<model>/<run>/` already accommodates every
  future stage — layout and board artifacts slot into the same run contract.
