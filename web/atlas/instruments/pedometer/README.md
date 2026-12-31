# StepLab hardware register

[Project ATLAS version guide](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/versions/) · [Dashboard](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/) · [SHA-256 checksums](versions/SHA256SUMS.txt)

**[Power Board C1 · optional three-AA rear board](rev-b3/r4/power-c1/)** · [KiCad](rev-b3/r4/power-c1/ATLAS-Power-C1-KiCad.zip) · [Gerbers](rev-b3/r4/power-c1/ATLAS-Power-C1-Gerbers.zip) · [Bench procedure](rev-b3/r4/power-c1/START-HERE.txt)

**[Pocket B3-R4 · screw terminals](rev-b3/r4/)** · [Review](rev-b3/r4/ATLAS-B3-R4-Review.pdf) · [KiCad](rev-b3/r4/ATLAS-Pocket-B3-R4-KiCad.zip) · [Gerbers](rev-b3/r4/Pocket-B3-R4-Gerbers.zip) · [Checksums](rev-b3/r4/SHA256SUMS.txt)

100 × 50 mm with two 3.81 mm screw blocks. Same netlist and electrical bench kit as B3-R3. Check fit and startup on hardware before fabrication.

**[Pocket B3-R3 · shared SDL prototype](rev-b3/r3/)** · [Review](rev-b3/r3/ATLAS-B3-R3-Review.pdf) · [KiCad](rev-b3/r3/ATLAS-Pocket-B3-R3-KiCad.zip) · [Gerbers](rev-b3/r3/Pocket-B3-R3-Gerbers.zip) · [Checksums](rev-b3/r3/SHA256SUMS.txt)

[Breadboard kit v1.0](rev-b3/r3/ATLAS-B3-R3-Bench-v1.0.zip) · [Illustrated bench guide](rev-b3/r3/ATLAS-B3-R3-Bench.pdf) · [Test sequence](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/rev-b3/r3/#breadboard)

96 × 50 mm. Four XIAO targets. Physical startup and module fit pending.

**[Current hardware · B2-R1 complete download](rev-b2/r1/StepLab-B-XIAO-Prototype-v0.3.zip)** · [B2 KiCad](rev-b2/r1/StepLab-B2-R1-KiCad.zip) · [B2 fabrication files](rev-b2/r1/StepLab-B2-R1-Gerbers.zip) · [B2 checksums](rev-b2/r1/SHA256SUMS.txt)

[Front view](rev-b2/r1/StepLab-B2-R1-Front.png) · [Back view](rev-b2/r1/StepLab-B2-R1-Back.png) · [Jumper notes](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/rev-b2/#board-views)

[GY-291 pre-fabrication bench kit v1.0](rev-b2/bench-v1/StepLab-GY291-3V3-Bench-v1.0.zip) · [Instructions](rev-b2/bench-v1/Kit/README.txt) · [Record sheet](rev-b2/bench-v1/Kit/Bench-record.csv)

Two earlier boards carry the Rev B marking. Identify them by components before flashing or ordering.

| Record | Physical identifier | Processor | Knob / button | Firmware |
|---|---|---|---|---|
| **Current B2-R1 · bench candidate** | REV B2 and R4/R5 by trimmer | CH32X035, ESP32C3 or ESP32S3 | D1 / D7 | [0.3](rev-b2/StepLab-B-Arduino.zip) |
| **Production Run 1 · B-AG** | JP1 and JP2 beside XIAO | CH32X035 | A0 / D2 | [0.2](versions/StepLab-Run1-v0.2.zip) |
| **Archived prototype · B-XIAO** | R4 and R5 between sockets | CH32X035, ESP32C3 or ESP32S3 | D1 / D7 | [0.3](rev-b/StepLab-B-Arduino.zip) |
| Archived A | Original Pocket layout | CH32X035 | A0 / D2 | [0.2](StepLab.zip) |

## Production Run 1 · recorded 2026-12-29

[Original fabrication ZIP](versions/Step-lab-XIAO.zip) · [Antigravity KiCad project](versions/StepLab-B-AG-20261229.zip) · [Parts](versions/BOM.csv) · [Assembly](versions/Assembly.txt)

The supplied production ZIP and the copy in Pocket.zip are byte-identical. All ten fabrication files match. The project download omits local history, configuration, session files and duplicate ZIP. Its design files retain their original labels. Resolve the parts list's magnetic buzzer versus the assembly sheet's piezo before fitting. Bench validation pending.

## Current B2-R1 · 29 December 2026

Use the corrected B2-R1 rear marking for fabrication. Earlier B2 fabrication files are superseded. [Engineering record](../../../../docs/instruments/steplab/B2-R1/README.md).

The owner-supplied Google AI revision uses a 74 × 50 mm carrier, female XIAO sockets, a protected buzzer driver and revised mounting clearances. Use the [B2 fit sheet](rev-b2/Fit.pdf), [parts list](rev-b2/BOM.csv), [assembly guide](rev-b2/r1/Assembly.txt) and [schematic](rev-b2/Schematic.pdf). Firmware 0.3 is unchanged. Review the [corrections and check results](rev-b2/r1/Verification.txt). Physical validation is pending.

## Earlier three-processor development

[Complete B-XIAO prototype ZIP](rev-b/StepLab-B-XIAO-Prototype-v0.3.zip) · [Original development commit](https://github.com/RandoSY/project-atlas/commit/57b72b8dfef832a1fc47dc28bbfbe4cdc3a4e372)

Keep each production run separate. Preserve the original ZIP and its digest. Give subsequent runs unique paths and board identifiers, record the matching firmware and source, and update this register and the ATLAS version guide together. Only designate a production run when its actual manufacturing files are identified. Record physical tests separately.
