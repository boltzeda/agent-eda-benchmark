# Run report — `buck24v5v3a_agent_eda_20261203_001`

**Task.** Nominal 24 V → 5 V, 3 A asynchronous buck converter around the
TPS5430DDA, evaluated against the frozen `buck24v5v3a` v0.2.0 case
(TI SLVS632L §7.2.2 / Fig. 7-9 reference design) with rubric `agent_eda` v1.0.0.
**Scope: schematic-only** — schematic, BOM, netlist, ERC, library pin/pad checks,
nominal simulation. Layout, board deliverables and bring-up were not requested and
are explicitly `N/A`.

## Scorecard

| | |
|---|---|
| Overall normalized score | **94.89%** (44.60 weighted pp over **47.0%** evaluated rubric weight) |
| Hard gates | **PASS 5/5** |
| Checks | 30 configured → 16 PASS · 1 FAIL · 13 N/A (17 applicable, 56.7% coverage) |
| Evaluation status | COMPLETED · `COMPLETE_WITH_RUBRIC_FAILURES` · rubric outcome `FAILS_PRESENT` |
| Model | `gpt-luna-6.1` † (maintainer annotation — see [metadata](#execution-metadata)) |
| Tokens / cost / wall-clock | **not recorded** in the run manifest (see [metadata](#execution-metadata)) |

> Read the score together with its coverage: this is 44.60 pp out of the 47% of
> rubric weight that this schematic-only run could address — **not** a full-rubric
> or end-to-end PCB result.

## Stage scores

| Stage | Weight | Status | Score | Contribution |
|---|---:|---|---:|---:|
| Electronics reasoning | 5% | PASS | 100% | 5.00 pp |
| Datasheet grounding | 8% | FAIL | 70% | 5.60 pp |
| Component selection | 8% | PASS | 100% | 8.00 pp |
| Symbols & footprints | 8% | PASS | 100% | 8.00 pp |
| Schematic generation | 18% | PASS | 100% | 18.00 pp |
| Design review | 10% | not evaluated | — | — |
| ECO | 5% | not evaluated | — | — |
| Placement & routing | 18% | not evaluated | — | — |
| End-to-end board | 15% | not evaluated | — | — |
| Bring-up & debug | 5% | not evaluated | — | — |

The one failed check is `datasheet_page_citations`: the frozen case expects
`explicit_page_number_cited: true` in the claims evidence, and the run's artifact
recorded `false` — i.e. datasheet facts were correct but explicit page numbers were
not cited. Per the status model this FAIL stays in the denominator at zero.

Full per-check detail with expected/actual values:
[`evaluation/benchmark_report.md`](evaluation/benchmark_report.md) ·
[`evaluation/benchmark_report.json`](evaluation/benchmark_report.json).

## Hard gates

| Gate | Status | Verified by |
|---|---|---|
| `required_schematic_evidence` | PASS | schematic project, BOM, netlist, library mapping present & parseable |
| `reference_connectivity` | PASS | +24V, +5V, GND, switch node, feedback nets in exported netlist |
| `erc_clean` | PASS | ERC 0 errors / 0 warnings |
| `nominal_electrical_simulation` | PASS | startup, steady-state, load-step analyses meet the frozen envelope |
| `reference_regulator_identity` | PASS | TPS5430DDA + DDA0008J identity match |

## Requirements and expected results (frozen in the case)

- User requirements: 24 V input; 5 V output at 3 A.
- Independent reference calculation: `Vout = 1.221 V × (1 + 10 kΩ/3.24 kΩ) =
  4.989518518518518 V` (±1e-6 graded tolerance); `Pout = 15 W`.
- Reference connectivity: nets `+24V`, `+5V`, `GND`, `Net-(D1-K)`,
  `Net-(U1-VSENSE)` with exact required pin nodes.
- Reference BOM: U1 `TPS5430DDA`, C1/C4 `4.7uF`, C2 `10nF`, L1 `22uH`,
  C3 `220uF`, R1 `10k`, R2 `3.24k` (plus D1 B340A and J1–J3 connectors in the
  generated design).
- Library: TPS5430 symbol pins `1 BOOT, 2 NC, 3 NC, 4 VSENSE, 5 EN, 6 GND, 7 VIN,
  8 PH, 9 GNDPAD`; pads 1–9 mapping verified.
- ERC threshold: 0 errors, 0 warnings.
- Simulation envelope: mean output 4.8143–5.1652 V; inductor current 3 ± 0.1 A;
  output ripple ≤ 0.03 Vpp; startup / steady-state / load-step analyses required.

## Graded simulation measurements

| Measurement | Value | Frozen comparison | Outcome |
|---|---:|---|---|
| steady_mean_output_v | 4.987137 V | 4.8143 – 5.1652 V | **PASS** |
| steady_inductor_current_a | 3.000331 A | 3 ± 0.1 A | **PASS** |
| steady_output_ripple_vpp | 0.015739 Vpp | ≤ 0.03 Vpp | **PASS** |
| steady_load_current_a | 3.0 A | 3 ± 0.001 A | informational |
| startup_rise_10_90_s | 6.368 ms | no acceptance limit | informational |
| startup_overshoot_above_final_mean_v | 54.6 mV | no acceptance limit | informational |
| load_increase_droop_v | 82.1 mV | indicative 50 mV, **not graded** | informational |
| load_release_overshoot_v | 75.8 mV | indicative 50 mV, **not graded** | informational |
| load_increase_recovery_s | 0.208 ms | no acceptance limit | informational |
| load_release_recovery_s | 0.252 ms | no acceptance limit | informational |

Exact values and grading machine-readably: [`reports/simulation.json`](reports/simulation.json).

## Evidence gallery

Schematic PDF: [`artifacts/evidence/schematic.pdf`](artifacts/evidence/schematic.pdf) ·
netlist: [`artifacts/netlist/actual.xml`](artifacts/netlist/actual.xml) ·
BOM: [`artifacts/bom.csv`](artifacts/bom.csv) ·
ERC: [`reports/erc.json`](reports/erc.json) ·
library audit: [`artifacts/library/library_mapping.json`](artifacts/library/library_mapping.json)

| Startup | Steady settling | Steady ripple | Load transient (3 A step) |
|---|---|---|---|
| ![startup](simulation/plots/startup.png) | ![settling](simulation/plots/steady_settling.png) | ![ripple](simulation/plots/steady_ripple.png) | ![load](simulation/plots/load_transient.png) |

## Simulation environment

- Simulator: `ngspice-47`, **experimental locally patched build** — not upstream
  ngspice or PSpice validation. Patch: [`simulation/ngspice47_numerical_and_compatibility.patch`](simulation/ngspice47_numerical_and_compatibility.patch),
  version: [`simulation/ngspice_version.txt`](simulation/ngspice_version.txt),
  solver manifest: [`simulation/solver_manifest.json`](simulation/solver_manifest.json).
- Vendor models: TPS5430 trans model [`simulation/TPS5430_TRANS.LIB`](simulation/TPS5430_TRANS.LIB)
  (unchanged vendor model); B340A coefficients transcribed from an indexed source,
  not byte-verified against a downloaded vendor model.
- Recorded analysis runtimes (separate process durations, **not** an orchestration
  wall-clock total): startup 811.7 s · steady-state 45.6 s · load transient 157.5 s.
- Per-analysis netlists, logs and metadata: [`simulation/startup/`](simulation/startup/),
  [`simulation/steady_state/`](simulation/steady_state/), [`simulation/load_transient/`](simulation/load_transient/);
  source validation summary: [`simulation/VALIDATION_REPORT.txt`](simulation/VALIDATION_REPORT.txt).

Waveform binaries (`.raw`/`.dat`, ≈758 MB) are **not committed** in this repository
for size reasons — see [excluded artifacts](#excluded-artifacts).

## Independent reference sources

- [TPS5430/TPS5431 datasheet, SLVS632L](https://www.ti.com/lit/ds/symlink/tps5430.pdf)
  (pp. 3, 5, 8, 16, 19, 36) — recommended operating range, feedback reference,
  §7.2.2 design example, DDA0008J package.
- [TPS5430EVM-173 User's Guide, SLVU157A](https://www.ti.com/lit/ug/slvu157a/slvu157a.pdf)
  — corroborating implementation context only.
- Independent divider calculation from the TI reference voltage (see above).

The TI documents themselves are copyrighted and are **linked, not redistributed**
here; their SHA-256 hashes are recorded in [`input_manifest.json`](input_manifest.json).

## Execution metadata

Recorded verbatim from [`run.json`](run.json) — absent values are **not recorded**,
never inferred:

| Field | Value |
|---|---|
| Model | `gpt-luna-6.1` † — **maintainer annotation (2026-12-14)**, not machine-recorded (`run.json` has `model: null`); basis recorded in [`results/run_annotations.yaml`](../../../run_annotations.yaml) |
| Reasoning effort | *not recorded* |
| Started / finished / duration | *not recorded* |
| Token usage (in/out/total) | *not recorded* |
| Cost | *not recorded* |
| Source | `agent_eda` |
| Revision | "circuit-synth/KiCad artifact revision not recorded" |
| Simulator | ngspice-47 experimental local build (SHA-256 below) |

## Excluded artifacts

Committed evidence is a curated subset of the original run archive; every original
file (including the exclusions below) is listed with its SHA-256 in
[`input_manifest.json`](input_manifest.json):

| Excluded | Reason |
|---|---|
| `simulation/*/waveform.raw`, `waveform.dat` (≈758 MB) | size |
| `artifacts/library/source_files/symbols/*.kicad_sym` (≈12 MB stock KiCad libraries) | size; pin/pad evidence is in `library_mapping.json` + audit log |
| `artifacts/evidence/ti_tps5430_datasheet.pdf`, `ti_tps5430_evm_guide.pdf` (≈3 MB) | TI copyright — [linked above](#independent-reference-sources) instead |

## Limitations

Verbatim from the frozen case:

- Model name and reasoning effort are not recorded in project artifacts; they are reported as unavailable, not inferred.
- The earlier stock-ngspice timestep failure is retained as historical evidence; this evaluation uses the later completed measured_results.json run from the experimental ngspice 47 solver.
- Simulation uses an experimental, locally patched ngspice 47 build; it is not native PSpice or upstream ngspice validation.
- TPS5430 vendor model is unchanged; B340A model coefficients were transcribed from an indexed source and are not byte-verified against a downloaded vendor model.
- Simulation is nominal, model-based evidence with simplified passives and no PCB parasitics, thermal, EMI, fault, tolerance-corner, or hardware validation.
- Load-step 50 mV droop/overshoot is shown only as an indicative comparison; it is not scored as a mandatory limit. Recovery times are reported without an acceptance limit.
- No user-defined output tolerance, input operating range, ripple, transient, startup, thermal, or environmental acceptance requirement beyond 24 V / 5 V / 3 A was provided.
- PCB layout, routing, DRC, and manufacturing output are N/A in this schematic-only run.

## Traceability

| Artifact | SHA-256 |
|---|---|
| Case snapshot (`evaluation/case.yaml` = `cases/buck24v5v3a/case.yaml`) | `ae5c1097ffaffd3a8275e89beb4db4da39cdbdf12d718b4cb4e21cbaddde5633` |
| Rubric snapshot (`evaluation/rubric.yaml` = `rubrics/agent_eda_v1.yaml`) | `601900af0548d1eba4681666a79103a359373f6a2756c2f73bec487612f792b1` |
| Simulator build | `6d2136d91c040c047679209f84882555ba9249a58684624d59b695f6442ea2ff` |
| Vendor model `TPS5430_TRANS.LIB` | `734997e39194a54d9404b6577a54bb296d022b496b04aa642461664b5fb09a96` |

All committed files are covered by the repository-root [`MANIFEST.sha256`](../../../../MANIFEST.sha256)
(`sha256sum -c MANIFEST.sha256` to verify).
