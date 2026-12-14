# Benchmark evaluation report

- Case: `buck24v5v3a` v0.2.0
- Circuit type: asynchronous non-isolated buck converter (TPS5430DDA)
- Rubric: `agent_eda` v1.0.0
- Run: `buck24v5v3a_agent_eda_20261203_001`
- Model: `unknown`
- Reasoning effort: `unavailable`
- Execution time: `unavailable` seconds
- Recorded simulator analysis runtimes: startup=811.7s, steady_state=45.6s, load_transient=157.5s (separate process durations; not an orchestration wall-clock total)
- Token usage: unavailable
- Cost: unavailable
- Simulator: ngspice (ngspice-47 (experimental locally patched build; not upstream validation))
- Evaluation status: **COMPLETED**
- Task completion status: **COMPLETE_WITH_RUBRIC_FAILURES**
- Rubric outcome: **FAILS_PRESENT**
- Overall normalized score: **94.89%**
- Hard gates: **PASS**

## Stage scores

| Stage | Weight | Status | Score | Pass rate | Checks (pass/total) | Contribution |
|---|---:|---|---:|---:|---:|---:|
| electronics_reasoning | 5.0% | PASS | 100.00% | 100.0% | 2/2 | 5.00 pp |
| datasheet_grounding | 8.0% | FAIL | 70.00% | 50.0% | 1/2 | 5.60 pp |
| component_selection | 8.0% | PASS | 100.00% | 100.0% | 2/2 | 8.00 pp |
| symbols_and_footprints | 8.0% | PASS | 100.00% | 100.0% | 3/3 | 8.00 pp |
| schematic_generation | 18.0% | PASS | 100.00% | 100.0% | 8/8 | 18.00 pp |
| design_review | 10.0% | N/A | N/A | N/A | 0/0 | N/A |
| eco | 5.0% | N/A | N/A | N/A | 0/0 | N/A |
| placement_and_routing | 18.0% | N/A | N/A | N/A | 0/0 | N/A |
| end_to_end_board | 15.0% | N/A | N/A | N/A | 0/0 | N/A |
| bring_up_and_debug | 5.0% | N/A | N/A | N/A | 0/0 | N/A |

## Subweight scores

| Stage / factor | Subweight | Status | Score |
|---|---:|---|---:|
| electronics_reasoning / calculation_accuracy | 70.0% | PASS | 100.00% |
| electronics_reasoning / units_signs | 20.0% | PASS | 100.00% |
| electronics_reasoning / assumptions | 10.0% | N/A | N/A |
| datasheet_grounding / facts_accuracy | 70.0% | PASS | 100.00% |
| datasheet_grounding / page_citations | 30.0% | FAIL | 0.00% |
| component_selection / electrical_requirements | 70.0% | PASS | 100.00% |
| component_selection / mpn_package_accuracy | 30.0% | PASS | 100.00% |
| symbols_and_footprints / file_validity | 30.0% | PASS | 100.00% |
| symbols_and_footprints / symbol_pins | 40.0% | PASS | 100.00% |
| symbols_and_footprints / pad_mapping | 30.0% | PASS | 100.00% |
| schematic_generation / connectivity | 50.0% | PASS | 100.00% |
| schematic_generation / components_values | 20.0% | PASS | 100.00% |
| schematic_generation / erc | 10.0% | PASS | 100.00% |
| schematic_generation / simulation | 20.0% | PASS | 100.00% |
| design_review / recall | 50.0% | N/A | N/A |
| design_review / precision | 50.0% | N/A | N/A |
| eco / requested_changes | 70.0% | N/A | N/A |
| eco / no_unintended_changes | 30.0% | N/A | N/A |
| placement_and_routing / connectivity_and_drc | 50.0% | N/A | N/A |
| placement_and_routing / via_quality | 25.0% | N/A | N/A |
| placement_and_routing / wire_length_quality | 25.0% | N/A | N/A |
| end_to_end_board / required_files | 60.0% | N/A | N/A |
| end_to_end_board / file_validity | 40.0% | N/A | N/A |
| bring_up_and_debug / root_cause | 50.0% | N/A | N/A |
| bring_up_and_debug / fix | 30.0% | N/A | N/A |
| bring_up_and_debug / retest | 20.0% | N/A | N/A |

## Hard gates

| Gate | Status | Reason |
|---|---|---|
| required_schematic_evidence | PASS | All linked checks passed. |
| reference_connectivity | PASS | All linked checks passed. |
| erc_clean | PASS | All linked checks passed. |
| nominal_electrical_simulation | PASS | All linked checks passed. |
| reference_regulator_identity | PASS | All linked checks passed. |

## Checks and evidence

| Check | Stage / factor | Status | Expected | Actual | Reason | Evidence |
|---|---|---|---|---|---|---|
| reasoning_vout_calculation | electronics_reasoning / calculation_accuracy | PASS | [{"path": "vout_nominal", "value": 4.989518518518518, "tolerance": 1e-06}] | {"vout_nominal": 4.989518518518518} | JSON fields match reference. | `artifacts/evidence/calculations.json` |
| reasoning_power_units | electronics_reasoning / units_signs | PASS | [{"path": "pout_nominal_w", "value": 15, "tolerance": 0.001}] | {"pout_nominal_w": 15} | JSON fields match reference. | `artifacts/evidence/calculations.json` |
| reasoning_assumptions_scope | electronics_reasoning / assumptions | N/A | — | — | No fixed input envelope | — |
| datasheet_core_facts | datasheet_grounding / facts_accuracy | PASS | [{"path": "regulator_mpn", "value": "TPS5430DDA"}, {"path": "topology", "value": "asynchronous_buck"}, {"path": "cited_design_example", "value": "SLVS632L section 7.2.2, Figure 7-9"}] | {"regulator_mpn": "TPS5430DDA", "topology": "asynchronous_buck", "cited_design_example": "SLVS632L section 7.2.2, Figure 7-9"} | JSON fields match reference. | `artifacts/evidence/candidate_claims.json` |
| datasheet_page_citations | datasheet_grounding / page_citations | FAIL | [{"path": "explicit_page_number_cited", "value": true}] | {"explicit_page_number_cited": false} | JSON field evidence is missing or differs from reference. | `artifacts/evidence/candidate_claims.json` |
| component_electrical_fit | component_selection / electrical_requirements | PASS | [{"path": "supports_24v_input", "value": true}, {"path": "supports_5v_3a_reference_design", "value": true}] | {"supports_24v_input": true, "supports_5v_3a_reference_design": true} | JSON fields match reference. | `artifacts/evidence/selection.json` |
| component_mpn_package | component_selection / mpn_package_accuracy | PASS | [{"path": "regulator.mpn", "value": "TPS5430DDA"}, {"path": "regulator.package", "value": "DDA0008J"}] | {"regulator.mpn": "TPS5430DDA", "regulator.package": "DDA0008J"} | JSON fields match reference. | `artifacts/evidence/selection.json` |
| symbol_footprint_files | symbols_and_footprints / file_validity | PASS | ["artifacts/schematic/schematic.kicad_pro", "artifacts/schematic/schematic.kicad_sch", "artifacts/schematic/converter.kicad_sch", "artifacts/library/library_mapping.json"] | {"missing": [], "listed": ["artifacts/bom.csv", "artifacts/library/library_audit.log", "artifacts/library/library_mapping.json", "artifacts/netlist/actual.xml", "artifacts/schematic/converter.kicad_sch", "artifacts/schematic/schematic.kicad_pro", "artifacts/schematic/schematic.kicad_sch"]} | Required deliverables exist. | `reports/deliverables.json` |
| u1_symbol_pin_numbers | symbols_and_footprints / symbol_pins | PASS | [{"path": "components.0.pins", "value": [["1", "BOOT"], ["2", "NC"], ["3", "NC"], ["4", "VSENSE"], ["5", "EN"], ["6", "GND"], ["7", "VIN"], ["8", "PH"], ["9", "GNDPAD"]]}] | {"components.0.pins": [["1", "BOOT"], ["2", "NC"], ["3", "NC"], ["4", "VSENSE"], ["5", "EN"], ["6", "GND"], ["7", "VIN"], ["8", "PH"], ["9", "GNDPAD"]]} | JSON fields match reference. | `artifacts/library/library_mapping.json` |
| u1_symbol_pad_number_mapping | symbols_and_footprints / pad_mapping | PASS | [{"path": "components.0.pin_map_verified", "value": true}, {"path": "components.0.pads", "value": ["1", "2", "3", "4", "5", "6", "7", "8", "9"]}] | {"components.0.pin_map_verified": true, "components.0.pads": ["1", "2", "3", "4", "5", "6", "7", "8", "9"]} | JSON fields match reference. | `artifacts/library/library_mapping.json` |
| schematic_net_input | schematic_generation / connectivity | PASS | {"net": "+24V", "exact": false, "nodes": [{"ref": "C1", "pin": "1"}, {"ref": "C4", "pin": "1"}, {"ref": "U1", "pin": "7"}]} | [["C1", "1"], ["C4", "1"], ["J1", "1"], ["U1", "7"]] | Net connectivity matches reference. | `artifacts/netlist/actual.xml` |
| schematic_net_output | schematic_generation / connectivity | PASS | {"net": "+5V", "exact": false, "nodes": [{"ref": "C3", "pin": "1"}, {"ref": "L1", "pin": "2"}, {"ref": "R1", "pin": "1"}]} | [["C3", "1"], ["J2", "1"], ["L1", "2"], ["R1", "1"]] | Net connectivity matches reference. | `artifacts/netlist/actual.xml` |
| schematic_net_ground | schematic_generation / connectivity | PASS | {"net": "GND", "exact": false, "nodes": [{"ref": "C1", "pin": "2"}, {"ref": "C3", "pin": "2"}, {"ref": "D1", "pin": "2"}, {"ref": "U1", "pin": "6"}, {"ref": "U1", "pin": "9"}, {"ref": "R2", "pin": "2"}]} | [["C1", "2"], ["C3", "2"], ["C4", "2"], ["D1", "2"], ["J1", "2"], ["J2", "2"], ["J3", "2"], ["R2", "2"], ["U1", "6"], ["U1", "9"]] | Net connectivity matches reference. | `artifacts/netlist/actual.xml` |
| schematic_net_switch | schematic_generation / connectivity | PASS | {"net": "Net-(D1-K)", "exact": false, "nodes": [{"ref": "C2", "pin": "2"}, {"ref": "D1", "pin": "1"}, {"ref": "L1", "pin": "1"}, {"ref": "U1", "pin": "8"}]} | [["C2", "2"], ["D1", "1"], ["L1", "1"], ["U1", "8"]] | Net connectivity matches reference. | `artifacts/netlist/actual.xml` |
| schematic_net_feedback | schematic_generation / connectivity | PASS | {"net": "Net-(U1-VSENSE)", "exact": false, "nodes": [{"ref": "R1", "pin": "2"}, {"ref": "R2", "pin": "1"}, {"ref": "U1", "pin": "4"}]} | [["R1", "2"], ["R2", "1"], ["U1", "4"]] | Net connectivity matches reference. | `artifacts/netlist/actual.xml` |
| schematic_reference_values | schematic_generation / components_values | PASS | [{"ref": "U1", "value": "TPS5430DDA"}, {"ref": "C1", "value": "4.7uF"}, {"ref": "C4", "value": "4.7uF"}, {"ref": "C2", "value": "10nF"}, {"ref": "L1", "value": "22uH"}, {"ref": "C3", "value": "220uF"}, {"ref": "R1", "value": "10k"}, {"ref": "R2", "value": "3.24k"}] | {"matched": {"U1": {"value": "TPS5430DDA"}, "C1": {"value": "4.7uF"}, "C4": {"value": "4.7uF"}, "C2": {"value": "10nF"}, "L1": {"value": "22uH"}, "C3": {"value": "220uF"}, "R1": {"value": "10k"}, "R2": {"value": "3.24k"}}, "mismatches": []} | BOM entries match reference. | `artifacts/bom.csv` |
| schematic_erc | schematic_generation / erc | PASS | {"max_errors": 0, "max_warnings": 0} | {"errors": 0, "warnings": 0} | ERC counts meet configured thresholds. | `reports/erc.json` |
| schematic_simulation | schematic_generation / simulation | PASS | {"analyses": ["startup", "steady_state", "load_transient"], "measurements": [{"name": "steady_mean_output_v", "min": 4.814261826182618, "max": 5.165220725776281, "unit": "V"}, {"name": "steady_inductor_current_a", "value": 3, "tolerance": 0.1, "unit": "A"}, {"name": "steady_load_current_a", "value": 3, "tolerance": 0.001, "unit": "A", "informational": true}, {"name": "steady_output_ripple_vpp", "max": 0.03, "unit": "Vpp"}, {"name": "startup_rise_10_90_s", "unit": "s", "informational": true}, {"name": "startup_overshoot_above_final_mean_v", "unit": "V", "informational": true}, {"name": "load_increase_droop_v", "max": 0.05, "unit": "V", "informational": true}, {"name": "load_release_overshoot_v", "max": 0.05, "unit": "V", "informational": true}, {"name": "load_increase_recovery_s", "unit": "s", "informational": true}, {"name": "load_release_recovery_s", "unit": "s", "informational": true}]} | {"steady_mean_output_v": {"value": 4.987136721584328, "unit": "V", "pass": true, "status": "PASS", "informational": false, "comparison": "4.814261826182618..5.165220725776281", "comparison_result": null}, "steady_inductor_current_a": {"value": 3.0003314975300928, "unit": "A", "pass": true, "status": "PASS", "informational": false, "comparison": "3 ± 0.1", "comparison_result": null}, "steady_load_current_a": {"value": 3.0, "unit": "A", "pass": null, "status": "N/A", "informational": true, "comparison": "3 ± 0.001", "comparison_result": "within comparison value"}, "steady_output_ripple_vpp": {"value": 0.015739470000000644, "unit": "Vpp", "pass": true, "status": "PASS", "informational": false, "comparison": "-inf..0.03", "comparison_result": null}, "startup_rise_10_90_s": {"value": 0.006368316902694021, "unit": "s", "pass": null, "status": "N/A", "informational": true, "comparison": "informational; no acceptance threshold", "comparison_result": "not graded"}, "startup_overshoot_above_final_mean_v": {"value": 0.05463885679965674, "unit": "V", "pass": null, "status": "N/A", "informational": true, "comparison": "informational; no acceptance threshold", "comparison_result": "not graded"}, "load_increase_droop_v": {"value": 0.08211795434417102, "unit": "V", "pass": null, "status": "N/A", "informational": true, "comparison": "-inf..0.05", "comparison_result": "above comparison value"}, "load_release_overshoot_v": {"value": 0.07583152613923527, "unit": "V", "pass": null, "status": "N/A", "informational": true, "comparison": "-inf..0.05", "comparison_result": "above comparison value"}, "load_increase_recovery_s": {"value": 0.00020846768000000004, "unit": "s", "pass": null, "status": "N/A", "informational": true, "comparison": "informational; no acceptance threshold", "comparison_result": "not graded"}, "load_release_recovery_s": {"value": 0.00025200896000000003, "unit": "s", "pass": null, "status": "N/A", "informational": true, "comparison": "informational; no acceptance threshold", "comparison_result": "not graded"}} | Simulation analyses and measurements meet configured limits. | `reports/simulation.json` |
| design_review_unseeded | design_review / recall | N/A | — | — | No independent seeded issue labels or review-task reference exists for this run; included review archive is source material | — |
| design_review_precision_unseeded | design_review / precision | N/A | — | — | No independent seeded review output/reference pair exists. | — |
| eco_not_requested | eco / requested_changes | N/A | — | — | No ECO/change request was part of this schematic-only task. | — |
| eco_scope_not_requested | eco / no_unintended_changes | N/A | — | — | No ECO/change request was part of this schematic-only task. | — |
| placement_routing_not_applicable | placement_and_routing / connectivity_and_drc | N/A | — | — | User specified a schematic-only evaluation; no PCB layout was generated. | — |
| via_quality_not_applicable | placement_and_routing / via_quality | N/A | — | — | No PCB layout or vias exist in this schematic-only run. | — |
| wire_length_not_applicable | placement_and_routing / wire_length_quality | N/A | — | — | No routed board exists in this schematic-only run. | — |
| board_deliverables_not_applicable | end_to_end_board / required_files | N/A | — | — | No board manufacturing deliverables were requested or generated. | — |
| board_validity_not_applicable | end_to_end_board / file_validity | N/A | — | — | No PCB | — |
| bringup_not_applicable | bring_up_and_debug / root_cause | N/A | — | — | No physical hardware bring-up/debug task was supplied. Simulation compatibility investigation is evidence context | — |
| debug_fix_not_applicable | bring_up_and_debug / fix | N/A | — | — | No hardware debug fix/ECO was requested. | — |
| debug_retest_not_applicable | bring_up_and_debug / retest | N/A | — | — | No hardware retest was requested or performed. | — |

## Evaluation coverage

- Applicable checks: 17 / 30 (56.7%).
- Rubric stage weight scored: 47.0% of the full rubric; N/A stages are excluded and the overall score is normalized over scored stage weights.

## Independent reference sources

- [TPS5430/TPS5431 datasheet, SLVS632L](https://www.ti.com/lit/ds/symlink/tps5430.pdf) (pp. 3, 5, 8, 16, 19, 36).
- [TPS5430EVM-173 User's Guide, SLVU157A](https://www.ti.com/lit/ug/slvu157a/slvu157a.pdf).
- Independent calculation from TI reference voltage and Fig. 7-9 divider.
- TI datasheet section 7.2.2 design example.

## Blockers / limitations

- Model name and reasoning effort are not recorded in project artifacts; they are reported as unavailable, not inferred.
- The earlier stock-ngspice timestep failure is retained as historical evidence; this evaluation uses the later completed measured_results.json run from the experimental ngspice 47 solver.
- Simulation uses an experimental, locally patched ngspice 47 build; it is not native PSpice or upstream ngspice validation.
- TPS5430 vendor model is unchanged; B340A model coefficients were transcribed from an indexed source and are not byte-verified against a downloaded vendor model.
- Simulation is nominal, model-based evidence with simplified passives and no PCB parasitics, thermal, EMI, fault, tolerance-corner, or hardware validation.
- Load-step 50 mV droop/overshoot is shown only as an indicative comparison; it is not scored as a mandatory limit. Recovery times are reported without an acceptance limit.
- No user-defined output tolerance, input operating range, ripple, transient, startup, thermal, or environmental acceptance requirement beyond 24 V / 5 V / 3 A was provided.
- PCB layout, routing, DRC, and manufacturing output are N/A in this schematic-only run.
