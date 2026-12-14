24 V to 5 V, 3 A buck-converter schematic

STATUS
Native KiCad schematic generated. ERC and full physical-pin connectivity checks pass.
Nominal startup, 5V/3A regulation, ripple and load-response simulations now complete using a
project-local experimental ngspice numerical/compatibility fix. The original TI library and
schematics remain unchanged. Load-step excursions exceed the TI EVM typical50mV benchmark;
no user transient limit was supplied. This remains a review artifact, not a manufacturing release.
No user-directed checks were skipped. Native PSpice is not installed and was not executed.
Current report: verification/compatibility/deep_investigation/VALIDATION_REPORT.txt.
Earlier stock-ngspice failures below are retained as historical evidence, not current validation status.

OPEN THESE FILES
schematic/schematic.kicad_pro    KiCad project
schematic/schematic.kicad_sch    Root sheet; open converter child sheet
schematic/converter.kicad_sch    Complete converter circuit, including terminals
verification/buck_24v_5v_3a.pdf  Viewable two-page schematic; circuit on page 2
BOM.csv                        Parts/specifications and footprints

CIRCUIT
24 V DC nominal -> TPS5430DDA asynchronous buck -> 5 V nominal, 3 A maximum design load.
Common input/output GND, no galvanic isolation. Design envelope assumed 19.2–28.8 V.
Reference: TI datasheet SLVS632L section 7.2.2 Fig 7-9 and TPS5430EVM-173 SLVU157A.

U1 TPS5430DDA (SOIC-8 PowerPAD; not TPS5431)
L1 22 uH MSS1278-223MLB
D1 B340A-13-F (40 V, 3 A Schottky, SMA)
C1/C4 each 4.7 uF, 50 V X5R/X7R, 1812
C2 10 nF, 50 V X7R, 0603; between BOOT pin 1 and PH pin 8
C3 220 uF 10 V POSCAP 10TPB220M; 40 milliohm maximum ESR
R1 10 kohm upper: output to FB; R2 3.24 kohm lower: FB to GND; both 1%, 0603
Nominal calculated output 4.9895 V. Worst-case reference + resistor tolerance estimate
4.814–5.165 V over the datasheet junction-temperature range, excluding load/line/dynamic errors.
This is not a precision 5.000 V supply.

J1: pin 1 positive input, pin 2 GND.
J2: pin 1 positive output, pin 2 GND.
J3: pin 1 ENA, pin 2 GND. OPEN = run; jumper short = off. Never drive ENA with 24 V.
U1 pins 2 and 3 NC; pin 6 GND and exposed pad 9 GND.
D1 cathode pad 1 PH/SW, anode pad 2 GND. C3 positive pad 1 output.

CHECKS ACTUALLY RUN
Plugin circuit-synth generator, hierarchical placement and connection-aware wiring.
KiCad CLI 10.0.4 ERC: zero errors, zero warnings; no remaining ERC violations.
KiCad XML export: all 12 physical parts and all 9 pin/net groups matched intended circuit.
Every physical part has a stock symbol and footprint; U1 package/thermal-pad pin map reviewed.
PDF rendered and visually inspected. Native default drawing is sparse; zoom for small labels.
Focused checker: python3 verification/verify_design.py. This is not a full repository test-suite pass.

HISTORICAL INITIAL SIMULATION LIMITATION — superseded by the current validation report
The following describes the initial failed baseline, not the completed repaired-solver results.
TI exact TPS5430 plaintext PSpice model, 2014 Final 1.00, retained unmodified.
SHA-256 734997e39194a54d9404b6577a54bb296d022b496b04aa642461664b5fb09a96.
Deck terminal order matches package mapping 1,5,6,2,3,9,8,7,4.
Native ngspice parser initially rejected PSpice syntax. PSpice mode needed a deck-level
constant temper=25 for compatibility (no vendor-file edit). Both default integration and
Gear retry then aborted around 0.394 ms in an internal TI latch diode. Requested run was
15 ms. Saved 19,614-row partial raw data and labeled plot are NOT evidence of regulation.
Diode is a generic illustrative model, not the vendor-exact B340A. Passives nominal linear.
No valid startup, ripple, load-step, efficiency, loop-stability or fault result is claimed.
Remaining simulation work: use supported PSpice or resolve model compatibility before approval.

IMPORTANT CONSTRUCTION RISKS
Use regulated, current-limited/fused positive DC input. Reverse-polarity, hot-plug surge,
automotive load-dump and independent fail-safe output OVP protection are not implemented.
3 A continuous operation needs a proper PCB and measured thermal performance.
D1 conduction loss estimated at about 1.19 W at 24 V input/3 A, assuming 0.5 V forward drop.
Give D1 adequate copper or redesign for a better thermal package/synchronous converter.
Solder U1 exposed pad to GND with thermal vias. Keep hot switching loops very short.
Keep FB away from SW and sense at the output capacitor. Do not replace C3 with arbitrary
ceramic capacitors: output ESR participates in stability. Do not build on solderless breadboard.
Exact passive ordering suffixes, connector mating and solder-paste/thermal-via process
must be confirmed before procurement/manufacture. No PCB placement, routing or DRC performed.

SOURCES AND EVIDENCE
Manufacturer datasheet and EVM PDF copies: evidence/datasheet.pdf, evidence/evm.pdf.
https://www.ti.com/lit/ds/symlink/tps5430.pdf
https://www.ti.com/lit/ug/slvu157a/slvu157a.pdf
https://www.ti.com/lit/zip/SLVMCU8
Detailed rationale: evidence/design.txt
Library mapping: evidence/library_mapping.json
Final electrical-rule report: verification/erc.json
Connectivity and simulation status: verification/verification_summary.json
Failed-run logs, original model, deck, partial data and plot: verification/
Earlier ERC reports and old child sheet retained as iteration evidence; only converter.kicad_sch
is referenced by the final root schematic. No custom KiCad libraries required.
