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
