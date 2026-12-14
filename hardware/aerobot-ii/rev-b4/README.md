# AERobot II Rev B.4 — Routed Release Candidate

This revision preserves the Rev B.3 dual-processor architecture (socketed ESP32-C3 SuperMini and PIC16F1847-I/P DIP-18), left-facing HC-SR04 connector, DRV8833 module, optical encoder ports, and 136 × 80 mm two-layer PCB.

[Download the complete editable KiCad project ZIP](AERobot_II_RevB_B4_Routed_Release_Candidate.zip?raw=true)

## Verification

- 209 electrical pads; 46 named functional nets; zero disconnected pad groups in the independent copper connectivity audit.
- 1,491 track segments, 156 vias.
- Zero modeled cross-net clearance violations (0.25 mm), drill spacing violations (0.25 mm), track/via edge and keepout conflicts, or PCB-to-netlist discrepancies.
- Complete ZIP tested for integrity. The archive contains 63 files, including the PCB, schematic, project settings, component libraries, BOM, netlist, processor pin assignments, routing preview and audit source.
- Corrected ESP32 GPIO3 and GPIO4 schematic electrical types to input.

**Engineering release candidate, not approved for fabrication.** Native KiCad 10-compatible opening, ERC, DRC, schematic/PCB parity, ground plane refill, thermal/return path review and manufacturing outputs are outstanding. Verify exact modules and power behavior before ordering boards. The generated routes are not manually optimized. Refer to the included validation and release-status documentation.

Archive SHA-256: `a3109706843baec1001e4a1f920fd96876be1107e9c914954e8f0646e12ba16f`

Git blob SHA-1: `6ddcf20afe83b6183342997baa506dc989755f1e`

Related: [ATLAS Open Motion firmware](../../../software/atlas-rekabit-extension/open-motion/v0.1.0/).
