# StepLab hardware register

[Project ATLAS version guide](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/versions/) · [Dashboard](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/) · [SHA-256 checksums](versions/SHA256SUMS.txt)

Two boards carry the Rev B marking. Identify them by components before flashing or ordering.

| Record | Physical identifier | Processor | Knob / button | Firmware |
|---|---|---|---|---|
| **Production Run 1 · B-AG** | JP1 and JP2 beside XIAO | CH32X035 | A0 / D2 | [0.2](versions/StepLab-Run1-v0.2.zip) |
| **Prototype · B-XIAO** | R4 and R5 between sockets | CH32X035, ESP32C3 or ESP32S3 | D1 / D7 | [0.3](rev-b/StepLab-B-Arduino.zip) |
| Archived A | Original Pocket layout | CH32X035 | A0 / D2 | [0.2](StepLab.zip) |

## Production Run 1 · recorded 2026-12-29

[Original fabrication ZIP](versions/Step-lab-XIAO.zip) · [Antigravity KiCad project](versions/StepLab-B-AG-20261229.zip) · [Parts](versions/BOM.csv) · [Assembly](versions/Assembly.txt)

The supplied production ZIP and the copy in Pocket.zip are byte-identical. All ten fabrication files match. The project download omits local history, configuration, session files and duplicate ZIP. Its design files retain their original labels. Resolve the parts list's magnetic buzzer versus the assembly sheet's piezo before fitting. Bench validation pending.

## Three-processor development

[Complete B-XIAO prototype ZIP](rev-b/StepLab-B-XIAO-Prototype-v0.3.zip) · [Original development commit](https://github.com/RandoSY/project-atlas/commit/57b72b8dfef832a1fc47dc28bbfbe4cdc3a4e372)

Keep each production run separate. Preserve the original ZIP and its digest. Give subsequent runs unique paths and board identifiers, record the matching firmware and source, and update this register and the ATLAS version guide together. Only designate a production run when its actual manufacturing files are identified. Record physical tests separately.
