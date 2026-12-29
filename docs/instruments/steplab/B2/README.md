> **Superseded for fabrication.** Use [B2-R1](../B2-R1/README.md) with corrected mounting hole copper clearance. This record and its verifier describe only the earlier download.

# StepLab B2 release record

29 December 2026 · Project ATLAS Instrument 06 · Hardware B2 · Firmware 0.3 · Bench candidate

[ATLAS B2 guide](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/rev-b2/) · [Hardware register](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/versions/) · [Dashboard](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/) · [Release commit](https://github.com/RandoSY/project-atlas/commit/c85d5133e1db07fca231133c8354d0fff6fa7cdf) · [Deployment 571](https://github.com/RandoSY/project-atlas/actions/runs/52629427942)

## Identify the board first

| Layout | Identification | Firmware | Role |
| --- | --- | --- | --- |
| B2 | REV B2 at right, R4 and R5 beside trimmer, 74 × 50 mm | 0.3, D1 knob and D7 switch | Current three-processor design |
| B-XIAO | REV B, R4 and R5 between sockets, 68 × 48 mm | 0.3, D1 knob and D7 switch | Previous three-processor design |
| B-AG | JP1 and JP2 beside processor, 68 × 48 mm | 0.2, A0 knob and D2 switch | Production Run 1, CH32X035 only |
| A | Original Pocket layout | 0.2, A0 knob and D2 switch | Archived |

The project owner supplied the Google AI revision in Pocket(1).zip and specified the name **StepLab-B-XIAO-Prototype-v0.3**. The ZIP name is shared with the earlier prototype. Keep the files in separate folders. The number 0.3 refers to firmware. The PCB marking identifies the hardware.

- [B2 ZIP pinned to this commit](https://raw.githubusercontent.com/RandoSY/project-atlas/c85d5133e1db07fca231133c8354d0fff6fa7cdf/web/atlas/instruments/pedometer/rev-b2/StepLab-B-XIAO-Prototype-v0.3.zip) contains StepLab-B2-KiCad.zip. SHA-256 `77d6b00a2cb5e52a309b116934e4fdc479b526a032af8ebb519fb9acaa23a6d9`.
- [Earlier socketed ZIP](https://raw.githubusercontent.com/RandoSY/project-atlas/9d938c35d87fbfc7ebe50f4ea8e968a4ba9ccef7/web/atlas/instruments/pedometer/rev-b/StepLab-B-XIAO-Prototype-v0.3.zip) contains StepLab-B-KiCad.zip. SHA-256 `e78e87eb8e7ee89f575f7b9bd19640aae67d680cfbaefe99ee82da9480d224e4`.
- [Production Run 1 fabrication ZIP](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/versions/Step-lab-XIAO.zip) remains unchanged. SHA-256 `293d4087004ecce44732843ca83dd61fe52b1a654aa11b16e942a6ab00903f63`.

## What changed

The supplied design retains the through-hole carrier and two 1×7 female sockets. It changes the hole centers to 67 × 43 mm and adds M2 copper keepouts. Print the B2 fit sheet at actual size. Recheck the case and the separate Twin AAA prototype. Power first tests through USB.

The designer added a 1N4148 flyback diode, a 100 kΩ transistor base pull-down and a polarized 47 µF supply capacitor. The supply bypass capacitor moved beside the socket. Axial resistors now use 10.16 mm pitch. The switch moved inward and the OLED has more clearance. The assembly sheet documents the revised routing and ground plane. These are design changes. Actual startup noise, buzzer feedback and supply behavior still need measurements.

The netlist connects U1 pads 2, 4, 5, 6 and 8 to KNOB, BEEP, SDA, SCL and KEY respectively. Those correspond to XIAO D1, D3, D4, D5 and D7. Diode D1 is a separate component. The resistor divider remains 6.2 kΩ, 10 kΩ linear pot and 1 kΩ. The existing CH32X035, ESP32C3 and ESP32S3 builds match this wiring. Source, tests and firmware were reused byte-for-byte from the previous verified build. No recompile or device flash was performed during B2 publication. Older firmware package notes that mention the B family apply to both socketed versions. Use B2 assembly documents for B2.

## Publication work

1. Recorded the input ZIP digest `37a9090b4c9b06e80f41087232230953d567bf2dff513d4c748007b65d047ba5`. Preserved the supplied PCB, schematic, project settings, local libraries, assembly instructions, PDFs and ten fabrication outputs. Excluded workstation session data and local history. Clarified the setup guide and added a parts CSV, identification notes, checksums and independent check reports.
2. Rendered the PCB from the uploaded KiCad layout. Packaged the supplied Gerbers and separate plated and nonplated drills. Added a complete ZIP, individual downloads and a [SHA-256 manifest](../../../../web/atlas/instruments/pedometer/rev-b2/SHA256SUMS.txt).
3. Updated the dashboard build tab, resources, Instruments, One-Dollar Laboratory, version register, previous prototype page, GitHub hardware index and What's New entry. Kept the original fabrication run and earlier archives at their prior URLs.
4. Verified all 26 committed files against local copies after downloading from GitHub. Tested the dashboard Build & Test link and widths at 360 and 1200 pixels in Chromium across the dashboard, resources, release page and version register.

## Reproduce the checks

Run the following from a checkout of this branch with Python 3, KiCad 10, unzip, Bash and a C++11 compiler. Use a new temporary directory. The pad check uses the Python interpreter with the KiCad pcbnew module installed.

```bash
root="$PWD"
docs="$root/docs/instruments/steplab/B2"
release="$root/web/atlas/instruments/pedometer/rev-b2"
python3 "$docs/verify.py" "$release"
work=$(mktemp -d)
cd "$work"
unzip -q "$release/StepLab-B2-KiCad.zip"
unzip -q "$release/StepLab-B2-Gerbers.zip" -d cam
diff -qr cam Pocket/fab
cd Pocket
kicad-cli sch erc Pocket.kicad_sch -o ../erc.txt
kicad-cli pcb drc --schematic-parity Pocket.kicad_pcb -o ../drc.txt
kicad-cli sch export netlist --format kicadxml -o ../net.xml Pocket.kicad_sch
python3 "$docs/compare_pads.py"
cd "$work"
unzip -q "$release/StepLab-B-Arduino.zip" -d firmware
cd firmware
bash tests.sh
```

The standalone verifier also accepts the full B2 ZIP as its only argument. It checks the outer hash, inner hashes, nested archives, PCB and all ten fabrication files. The older same-name ZIP was deliberately tested and rejected.

### Results and limits

- KiCad 10.0.8 reported zero ERC errors or warnings, zero DRC errors, zero unconnected pads and zero schematic parity issues. Nine library mismatch warnings remain on H1–H4, R2, R3, R5, SW1 and C1. The 21 placed footprints match library pad numbers, positions, shapes, sizes and drills after orientation. This check does not establish identical footprint graphics, clearances or models. Review differences before updating placed footprints.
- Fresh plots matched copper, outline and drill commands after generator and date metadata were removed. Mask and silkscreen round-rectangle aperture parameters differed between the supplied KiCad 10.0.3 output and the 10.0.8 check plots. The original 10.0.3 set is published intact. Review the board house preview before ordering.
- Four host tests passed for synthetic steps, storage rollover and damaged reports, ESP32 write failure, the 39 threshold counters and interval totals. No physical assembly or walking results are claimed.

## Next evidence to record

For each processor, record date, board ID, supply, GY-291 orientation and switch continuity. Confirm OLED and sensor operation, knob endpoints, chirps on and off, counted steps, interval totals and USB history after power cycling. Include walker code, placement, gait and observed steps. The firmware reports family B, so add B2 manually. Export data before changing modules. Promote a later production run only with the actual submitted CAM ZIP, its digest, matching source and firmware, and a separate bench record. Keep Run 1 intact.

## Live publication check

On 29 December 2026 the public ATLAS version guide identified Rev B2 as the current 74 × 50 mm design. The correct PCB order is B2, sometimes spoken as 2B. Use B2 in filenames and experiment records.

All 25 public paths checked successfully. Downloadable files matched byte-for-byte. Rendered HTML and news data were checked for B2 and release links because ATLAS adds navigation during deployment. A second download from the [public B2 ZIP URL](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/rev-b2/StepLab-B-XIAO-Prototype-v0.3.zip) passed verify.py. The public Run 1 ZIP retained its recorded SHA-256.

For the next update, preserve the previous release path and create a new one. Add the source digest, version-specific fit sheet, warnings, test results and public download verification to the new record. Keep the hardware marking and firmware number separate.
