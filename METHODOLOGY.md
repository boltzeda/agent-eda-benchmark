# Benchmark methodology

This document specifies exactly how Agent-EDA benchmark scores are produced. It
matches the implementation in [`evaluator/scoring.py`](evaluator/scoring.py) — the
evaluator is the single source of truth, and published numbers are always generated
from its `benchmark_report.json` output.

- Report schema: `benchmark_report.json` (`report_schema_version: 1`)
- Rubric: `agent_eda` v1.0.0 ([`rubrics/agent_eda_v1.yaml`](rubrics/agent_eda_v1.yaml))
- Run contract: v1 (`run.json`, see [`REPRODUCING.md`](REPRODUCING.md))

## Design principles

1. **Frozen, independent references.** A case YAML carries the expected values and
   check definitions *before* any candidate is scored. The evaluator never derives a
   reference from the candidate artifact. Cases are snapshotted into the run
   (`evaluation/case.yaml`, `evaluation/rubric.yaml`) and their SHA-256 hashes are
   recorded in `run.json`.
2. **Evidence files only.** Checks grade parseable artifacts (netlists, BOMs, ERC and
   simulation reports, JSON evidence) inside the run directory; paths may not escape it.
3. **Explicit absence, never silent credit.** Work that was not requested or does not
   apply must be marked `status: N/A` *in the case or run manifest*, with a reason.
   Missing declared evidence fails; missing undeclared evidence is NOT_STARTED.
4. **Failure stays in the denominator.** `FAIL`, `UNVERIFIED` and `NOT_STARTED` checks
   score zero and remain in the average. Only explicit `N/A` is excluded — from the
   factor means, from the stage subweights, and from the overall weight.
5. **No fabricated metadata.** Model identity, token usage, cost and wall-clock time
   are reported exactly as recorded in `run.json`; absent values are published as
   *not recorded*. Post-hoc metadata annotations are permitted only through
   [`results/run_annotations.yaml`](results/run_annotations.yaml) — always rendered with a
   `†` marker and their basis, and **never affecting scores**.

## Status taxonomy

| Status | Score | In denominator | Meaning |
|---|---:|---|---|
| `PASS` | 1.0 | yes | Evidence present and matching the frozen reference / thresholds |
| `FAIL` | 0.0 | yes | Evidence present and not matching |
| `UNVERIFIED` | 0.0 | yes | Evidence present but invalid or unsupported |
| `NOT_STARTED` | 0.0 | yes | Run omitted a required artifact / no check exists for a rubric factor |
| `N/A` | excluded | no | Explicitly not applicable, with a reason, in case or run manifest |

`NOT_STARTED` is also the safety net for rubric factors with no case check — a stage
cannot earn points for a factor nobody defined a check for.

## Rubric: stages, weights and factors

Stage weights sum to 1.0; factors within each stage sum to 1.0.

| Stage | Weight | Factors (subweight) |
|---|---:|---|
| Electronics reasoning | 5% | calculation_accuracy 0.70 · units_signs 0.20 · assumptions 0.10 |
| Datasheet grounding | 8% | facts_accuracy 0.70 · page_citations 0.30 |
| Component selection | 8% | electrical_requirements 0.70 · mpn_package_accuracy 0.30 |
| Symbols & footprints | 8% | file_validity 0.30 · symbol_pins 0.40 · pad_mapping 0.30 |
| Schematic generation | 18% | connectivity 0.50 · components_values 0.20 · erc 0.10 · simulation 0.20 |
| Design review | 10% | recall 0.50 · precision 0.50 |
| ECO | 5% | requested_changes 0.70 · no_unintended_changes 0.30 |
| Placement & routing | 18% | connectivity_and_drc 0.50 · via_quality 0.25 · wire_length_quality 0.25 |
| End-to-end board | 15% | required_files 0.60 · file_validity 0.40 |
| Bring-up & debug | 5% | root_cause 0.50 · fix 0.30 · retest 0.20 |

## Formulas

For a check `c`, the score is `s(c) ∈ {0, 1}` per the status table above.

**Factor score** — mean over its *applicable* (non-`N/A`) checks:

```
S_factor = ( Σ s(c) ) / n_checks(factor)
```

**Stage score** — subweight-weighted mean over *applicable* factors:

```
S_stage = Σ_f ( S_factor(f) · w_f ) / Σ_f w_f        (f: not N/A)
```

**Overall (normalized) score** — stage-weight-weighted mean over *evaluated* stages:

```
S_overall = Σ_g ( S_stage(g) · W_g ) / Σ_g W_g       (g: evaluated, i.e. not all-N/A)
```

The unnormalized numerator is published as `overall.weighted_points_before_normalization`
(in percentage points, "pp"), and the denominator as
`overall.evaluated_stage_weight`. **A normalized score is always read together with
its coverage** — `94.89% over 47% weight` and `94.89% over 100% weight` are different
claims; only the second would be a full-rubric result.

**Coverage** (published with every score):

- `check_coverage_rate = applicable checks / total checks`
- `evaluated_stage_weight = Σ W_g` over stages with at least one applicable check

**Status propagation** — factor and stage status are the worst of their applicable
checks, in the order `FAIL > NOT_STARTED > UNVERIFIED > PASS`.

### Worked example — `buck24v5v3a_agent_eda_20261203_001`

- 30 checks configured; 17 applicable, 13 `N/A` (schematic-only scope).
- Datasheet grounding: facts_accuracy PASS (1.0), page_citations FAIL (0.0)
  → `S = 1.0·0.70 + 0.0·0.30 = 0.70` → **70%**.
- All four other evaluated stages: 100%.
- Weighted points: `0.05·100 + 0.08·70 + 0.08·100 + 0.08·100 + 0.18·100 = 44.60 pp`.
- Evaluated stage weight: `5 + 8 + 8 + 8 + 18 = 47%`.
- Normalized overall: `44.60 / 0.47 = **94.89%**`.

## Hard gates

Every scoreable case must declare its applicable hard gates explicitly (a case
without gates cannot be scored). Each gate links a set of case checks; a gate is:

- **PASS** — at least one linked check passed and every linked check is `PASS` or `N/A`;
- **FAIL / NOT_STARTED / UNVERIFIED** — worst-of across linked checks;
- **N/A** — every linked check is explicitly `N/A`.

`hard_gate_pass = true` requires at least one PASS gate and no gate outside
{PASS, N/A}. Gates are pass/fail publication conditions; they do not enter the
weighted score.

The `buck24v5v3a` case declares five gates: `required_schematic_evidence`,
`reference_connectivity`, `erc_clean`, `nominal_electrical_simulation`,
`reference_regulator_identity`.

## Task completion status

| Value | Meaning |
|---|---|
| `COMPLETE` | Hard gates pass, no applicable check failed or is unverified |
| `COMPLETE_WITH_RUBRIC_FAILURES` | Hard gates pass, at least one applicable check failed |
| `COMPLETE_WITH_UNVERIFIED_CHECKS` | Hard gates pass, nothing failed but something is UNVERIFIED/NOT_STARTED |
| `INCOMPLETE_HARD_GATE_FAILURE` | At least one hard gate failed |

## Independence from PCBBench

This benchmark, its rubric (`agent_eda`), its cases and its evaluator are an
**independent evaluation methodology** developed by BoltzPCB. Scores published here
are **not the PCBBench official score**, are not produced with PCBBench tooling, and
are **not comparable** to PCBBench numbers: cases, references, acceptance limits,
weights, status semantics and normalization are all defined in this repository. Any
mention of PCBBench in these docs exists only to draw this distinction.

## Threats to validity

Scores inherit the limitations declared in each case and reproduced verbatim in the
run report — for the published run, notably: model identity unrecorded; simulation
performed with an experimental, locally patched ngspice 47 build (not upstream or
PSpice validation); vendor model provenance caveats; nominal model-based evidence
without parasitics, thermal, tolerance-corner or hardware validation. See the
[run report](results/buck24v5v3a/agent-eda/buck24v5v3a_agent_eda_20261203_001/README.md#limitations).
