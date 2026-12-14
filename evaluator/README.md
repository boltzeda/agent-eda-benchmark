# Agent-EDA benchmark evaluator

This standalone evaluator scores Agent-EDA or external model artifacts against frozen, versioned case references. It is independent of the PCBBench official score and does not change any generation workflow.

## Run directory contract (version 1)

Each run directory contains `run.json` and all listed artifacts. Artifact paths are relative to the run directory and may not escape it.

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
    "drc": "reports/drc.json",
    "routing": "reports/routing.json",
    "simulation": "reports/simulation.json"
  }
}
```

The case YAML contains the independent expected values and check definitions; the evaluator never learns a reference from the candidate artifact. Explicit `status: N/A` on a case check or an artifact mapping `{status: N/A, reason: ...}` is required to exclude work. A missing required file is FAIL if the run declared it, NOT_STARTED if the run omitted it. Invalid or unsupported evidence is UNVERIFIED. FAIL, UNVERIFIED, and NOT_STARTED checks all remain in the denominator with score zero.

For simulation, provide a normalized JSON report with an overall `status`, named `analyses` and named `measurements` (`value` and `unit`). The frozen case lists required analysis names and measurement limits. The adapter grades reported measurements; it does not execute ngspice or assert that the model represents the physical component beyond the provenance included in the report.

## CLI

From the repository root:

```bash
python -m pip install -r electronics/tools/benchmark_evaluator/requirements.txt
python -m electronics.tools.benchmark_evaluator \
  --run-dir path/to/run \
  --case electronics/benchmark/cases/buck24v5v3a/case.yaml \
  --rubric electronics/benchmark/profiles/agent_eda_v1.yaml
```

Reports are written to `<run-dir>/evaluation/benchmark_report.json` and `.md`. An external model uses the same run contract and case/rubric files.

The initial buck case is deliberately marked `pending_reference_data`; the evaluator refuses to score it until its expected connectivity, BOM, simulation criteria, layout limits, and other case references are supplied and frozen.
