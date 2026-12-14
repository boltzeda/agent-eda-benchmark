# Reproducing the benchmark

Everything published in this repository can be regenerated from committed files:
the evaluator reruns against the committed evidence, the test suite validates the
scoring logic, and the leaderboard/charts are rebuilt by scripts from evaluator
reports.

Requires Python **3.10+** and `pip`.

```bash
python3 -m pip install -r evaluator/requirements.txt
```

## 1. Verify the published result

```bash
cp -r results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001 /tmp/repro-run
python3 -m evaluator --run-dir /tmp/repro-run \
  --case cases/buck24v5v3a/case.yaml \
  --rubric rubrics/agent_eda_v1.yaml
```

The evaluator writes `<run-dir>/evaluation/benchmark_report.json` and `.md`.
Expected output (everything except the `generated_at` timestamp is byte-identical
to the committed `evaluation/benchmark_report.*`):

- Overall normalized score **94.89%** (`weighted_points_before_normalization`
  44.60 pp over `evaluated_stage_weight` 0.47)
- Hard gates **5/5 PASS**; task status `COMPLETE_WITH_RUBRIC_FAILURES`
- Check status counts: `PASS 16 · FAIL 1 · N/A 13 · UNVERIFIED 0 · NOT_STARTED 0`

This also proves the committed evidence set is self-sufficient (the run succeeds
without the excluded large binaries — see the run report's
[excluded artifacts](results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001/README.md#excluded-artifacts)).

> The evaluator's own `evaluator/README.md` shows the original in-tree invocation
> paths from the source project; in this repository the case/rubric paths above are
> canonical. The scoring code is unchanged.

## 2. Run the evaluator test suite

```bash
python3 -m pytest evaluator/tests -q
```

The suite (`test_scoring.py` plus the `synthetic_smoke_run` fixture) covers rubric
validation, status semantics, gate logic, adapters and report generation. The
`synthetic_smoke_v1` case is a **fixture, not a benchmark result** — it never
appears on the leaderboard.

## 3. Rebuild derived artifacts

```bash
python3 scripts/build_leaderboard.py   # regenerates results/LEADERBOARD.md
python3 scripts/generate_charts.py     # regenerates charts/*.svg
```

Both scan `results/*/*/*/evaluation/benchmark_report.json` and print what they
wrote. Do not edit `LEADERBOARD.md` by hand.

## 4. Integrity checks

```bash
sha256sum -c MANIFEST.sha256                        # every committed file
sha256sum results/buck24v5v3a/agent-eda/*/evaluation/case.yaml \
          results/buck24v5v3a/agent-eda/*/evaluation/rubric.yaml
# → must equal case_sha256 / rubric_sha256 recorded in that run's run.json
```

`input_manifest.json` inside each run lists **every file of the original run
archive** (including files excluded from this repo) with size + SHA-256, so any
excluded artifact can be verified against its hash when obtained separately.

## 5. Run contract (v1)

A run directory must contain a `run.json` with `run_schema_version: 1`:

```json
{
  "run_schema_version": 1,
  "run_id": "agent-eda-buck-run-001",
  "case_id": "buck24v5v3a",
  "model": "model-name-or-null",
  "reasoning_effort": "medium-or-null",
  "started_at": "RFC3339 timestamp or null",
  "finished_at": "RFC3339 timestamp or null",
  "duration_seconds": 0.0,
  "token_usage": {"input": null, "output": null, "total": null},
  "cost": {"amount": null, "currency": "USD", "pricing_version": null},
  "source": "agent_eda | external",
  "revision": "tool/version or null",
  "artifacts": {
    "netlist": "artifacts/netlist.xml",
    "bom": "artifacts/bom.csv",
    "erc": "reports/erc.json",
    "simulation": "reports/simulation.json"
  }
}
```

Rules enforced by the evaluator:

- Artifact paths are relative to the run directory and **may not escape it**.
- The run's `case_id` must match the selected case; the case must be `status: ready`.
- To exclude work you must say so explicitly: `status: N/A` on a case check, or an
  artifact mapping `{"status": "N/A", "reason": "..."}` in the manifest. Otherwise a
  declared-but-missing file is FAIL and an omitted one is NOT_STARTED — both score
  zero and stay in the denominator.
- Simulation evidence is a normalized JSON report (`status`, named `analyses`, named
  `measurements` with `value` + `unit`). The adapter grades reported measurements;
  it does not execute ngspice.
- Record `model`, `token_usage`, `cost` and `duration_seconds` if you have them;
  absent values are published as *not recorded* and never inferred.

## 6. Submitting an external-model run

External models use the same contract with `"source": "external"`, produce the same
artifact set for a published case, and are scored with the same case + rubric files:

```bash
python3 -m evaluator --run-dir path/to/external-run \
  --case cases/buck24v5v3a/case.yaml --rubric rubrics/agent_eda_v1.yaml
```

## 7. Adding a case

1. Write the case YAML with independent expected values, adapter checks, explicit
   `hard_gates` (a scoreable case must declare them) and a `limitations` list.
2. Freeze it: pin `case_version`, and record its SHA-256 in every run manifest
   (`case_sha256`) together with the rubric hash (`rubric_sha256`).
3. Only set `status: ready` once references are complete; while ground truth is
   being gathered use `status: pending_reference_data` with a `blockers` list — the
   evaluator refuses to score such cases.
