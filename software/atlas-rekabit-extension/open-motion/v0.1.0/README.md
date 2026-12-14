# ATLAS REKA:BIT Open Motion Firmware

**v0.1.0 | independent implementation | engineering preview | 2026-12-14**

An independently written PIC16F1827 motion-control core derived from the public Cytron MakeCode v1.2.3 host API, with two quadrature encoders, signed counts, velocity PI control, coherent snapshots and fault handling. No proprietary PIC binary or source was examined. This is a single-investigator public-interface implementation, not a formally segregated clean-room process.

## Start here

- Read [Programmer's User Guide (PDF)](docs/Programmers_Guide.pdf) and [register specification](docs/REGISTER_MAP.md).
- `sh tests/run.sh` runs desktop assertions with compiler warnings and undefined-behavior checking.
- `pic/Makefile` is an uncompiled XC8 reference target for an isolated PIC16F1827, not a drop-in REKA:BIT flash image. All actuator pins remain inputs; voltage/power is synthetic in that profile.
- `host/OpenMotion.h` is an uncompiled Arduino helper for the existing PlatformIO gateway.

## Release gates

Host tests passed. XC8, actual memory/timing fit, I2C ISR behavior, encoder electrical performance and target build are unverified. No factory HEX or board schematic is available. Motor/servo waveforms, ADC calibration, power supervision and the REKA:BIT board-specific actuator HAL are NOT implemented on target. Do not flash an original REKA:BIT. The portable core provides command semantics and desired actuator values, not physical PWM. This release deliberately deviates from stock behavior by requiring a motor command lease (500 ms default), latching faults, and reporting a private revision. Threshold bytes are stored only; no protection behavior is claimed. See the guide for the measurement and integration plan.

## Provenance

Input: uploaded `pxt-rekabit-master.zip` (v1.2.3, archive commit d685223faff2f77979edb4187dc375a3f69295f5; SHA-256 2d53909b096762194587eeec612d37e774ff4d3922c674b12a8996525c65dc0c). Public source: https://github.com/CytronTechnologies/pxt-rekabit. Device reference: https://www.microchip.com/en-us/product/PIC16F1827. Related project: https://github.com/RandoSY/project-atlas/tree/main/software/atlas-rekabit-extension. The public MIT source license is preserved under `docs/CYTRON_LICENSE.txt`.
