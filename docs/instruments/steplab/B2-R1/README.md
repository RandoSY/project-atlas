# StepLab B2-R1 · fabrication correction

[Current download page](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/rev-b2/) · [Gerbers and drills](../../../../web/atlas/instruments/pedometer/rev-b2/r1/StepLab-B2-R1-Gerbers.zip) · [KiCad](../../../../web/atlas/instruments/pedometer/rev-b2/r1/StepLab-B2-R1-KiCad.zip) · [Checksums](../../../../web/atlas/instruments/pedometer/rev-b2/r1/SHA256SUMS.txt)

StepLab B2-R1 | 29 December 2026 | Firmware 0.3
Use StepLab-B2-R1-Gerbers.zip for the board house. It supersedes
StepLab-B2-Gerbers.zip. Use all ten files from the same export.
Front legend REV B2, back legend STEPLAB POCKET B2-R1.
Board 74 x 50 mm, two layers, 1.6 mm FR-4, 1 oz copper. Four 2.4 mm
nonplated mounting holes on 67 x 43 mm centers. Check both drill files,
copper clearance, mask and polarity in the manufacturer's preview.
Check the B2 fit sheet at 100% against the actual modules before ordering.

KiCad 10.0.8 | Original B2 -> B2-R1
All nine warnings were lib_footprint_mismatch.
R2 and R3 (-90 degrees), R5 and C1 (180 degrees) and SW1 (+90 degrees)
had zero pad angle metadata despite rotated parts. The pads are circular
or rounded squares. The corrected angles preserve pad geometry.
H1 to H4 had their copper keepouts at drawing origin (0,0).
Moved each to the hole center and matched the project library. Each
24-sided keepout has a 2.73 mm outer vertex radius and 1.30 mm inner
vertex radius to clear its own 1.20 mm radius nonplated hole.
After refilling, measured minimum hole center to ground pour on each
side at each hole is 2.7063 mm, formerly 1.4505 mm. This leaves 1.5063 mm
nominal radial gap from the hole edge. Use insulated standoffs.
No changes to rule settings, schematic, net assignments, routing, pad
locations or drill geometry. Updated the rear legend and board revision.
Fabrication files regenerated together in KiCad 10.0.8. No mixing with
the earlier 10.0.3 plots. B2 schematic and fit sheet are still valid.

ERC 0 errors and 0 warnings. DRC 0 violations, 0 unconnected pads and
0 schematic parity issues. All 21 placed footprints passed pad comparison.
The same firmware 0.3 builds support all three XIAO boards. Run 1 (B-AG)
remains separate and uses firmware 0.2. Physical testing is pending.

## Release control and reproduction

B2-R1 means the first correction to the B2 layout. It is separate from the earlier CH32X035 production run. Retain the earlier B2 project for comparison only. Its copper keepouts were all centered at (0,0). The earlier pad comparison missed them because zones are separate from pads. The corrected footprint uses a 24-sided outer polygon with a central opening so its own nonplated pad remains outside the restriction. The 2.73 mm vertex radius keeps the midpoint of every side at least 2.70 mm from the center.

Compare the original and corrected Pocket folders using KiCad 10.0.8 with the pcbnew Python bindings. Run from this documentation folder. Set OLD and NEW to the two extracted absolute Pocket directory paths. The clearance script reads the single ground region in each of these specific KiCad plots. It is not a general Gerber viewer.

```bash
python3 compare.py "$OLD" "$NEW"
python3 clearance.py "$OLD/fab" "$NEW/fab"
cd "$NEW"
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations Pocket.kicad_pcb -o /tmp/b2r1-drc.txt
kicad-cli sch erc --exit-code-violations Pocket.kicad_sch -o /tmp/b2r1-erc.txt
```

The new archive verifier accepts either the complete ZIP or its r1 release folder. Use python3 verify.py followed by the path. Verify the manufacturer preview before authorizing fabrication. The corrected source and CAM are a bench candidate. No boards have been ordered as part of this change.

## Board identification and fixed J1 connections

[Front · REV B2](../../../../web/atlas/instruments/pedometer/rev-b2/r1/StepLab-B2-R1-Front.png) · [Back · B2-R1](../../../../web/atlas/instruments/pedometer/rev-b2/r1/StepLab-B2-R1-Back.png)

Both images were rendered in KiCad from the published B2-R1 board. The replotted front and rear silkscreen files match the fabrication ZIP apart from timestamps. A fresh zone refill and schematic parity check returned zero violations and zero unconnected pads.

Run 1 JP1 selected sensor power and JP2 tied CS high. The B2-R1 netlist fixes J1 pins 2 (VCC) and 3 (CS) to +3V3 and pin 6 (SDO) to ground. No additional bridge is required. U1 pin 14 (5 V) is unused. Test the actual GY-291 at 3.3 V supply and logic for I²C address 0x53 before ordering. See the [ADXL345 datasheet, Figure 40](https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf#page=17). These views and notes leave CAM, firmware and source archives unchanged.

## GY-291 pre-fabrication check · 29 December 2026

[Bench kit v1.0](../../../../web/atlas/instruments/pedometer/rev-b2/bench-v1/StepLab-GY291-3V3-Bench-v1.0.zip) · [Source](../../../../web/atlas/instruments/pedometer/rev-b2/bench-v1/Kit/GY291_Bench/GY291_Bench.ino) · [Procedure](../../../../web/atlas/instruments/pedometer/rev-b2/bench-v1/Kit/README.txt) · [Record sheet](../../../../web/atlas/instruments/pedometer/rev-b2/bench-v1/Kit/Bench-record.csv)

The standalone diagnostic is separate from walk firmware 0.3. Export walk data before flashing. The original 8,892-byte ZIP has SHA-256 `c8ffb66b6b879f579f1ee632f445714826da659d1939919be8f6f44e299dd1a6`. The extracted files are also included for review. The release does not change fabrication files or firmware builds.

Run `sh Kit/verification/run.sh` from the extracted directory with g++ installed. The publication check reproduced all 11 expected outcomes, including nine fault cases. The kit records prior compilation for all three targets. No physical measurements are recorded. Hold fabrication until the same module passes the voltage checks, three cold starts, six orientations, five minutes stationary and a match to the B2-R1 connections on all three processors. The diagnostic accepts either sensor address. B2-R1 requires 0x53.
