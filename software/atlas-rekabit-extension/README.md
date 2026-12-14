# ATLAS REKA:BIT Extension SDK

<p align="center">
  <img src="logo.webp" width="440" alt="ATLAS REKA:BIT Gateway project logo, illustrating the micro:bit, BLE and robotics bridge">
</p>

**Arduino C++ · PlatformIO · NimBLE · ROOT RT0**

An open-source extension SDK for the Cytron REKA:BIT and BBC micro:bit V2, bringing Arduino C++, PlatformIO, NimBLE communications, native hardware access and experimental ROOT RT0 robotics compatibility to an affordable dual-processor educational platform.

Part of [Project ATLAS](https://randosy.github.io/project-atlas/atlas/).

## Get started

The original Gateway v0.1.0 is the historical foundation of the Extension SDK. Its source, ZIP, documentation and tests remain unchanged in the versioned archive.

| Resource | Link |
| --- | --- |
| Download complete SDK | [Gateway v0.1.0 ZIP](../atlas-rekabit-gateway/v0.1.0/atlas-rekabit-gateway-0.1.0.zip?raw=true) |
| Release README | [v0.1.0 release](../atlas-rekabit-gateway/v0.1.0/) |
| Programmer's guide | [PDF](../atlas-rekabit-gateway/v0.1.0/docs/Programmers_Guide.pdf) · [Markdown](../atlas-rekabit-gateway/v0.1.0/docs/Programmers_Guide.md) |
| Arduino API | [API reference](../atlas-rekabit-gateway/v0.1.0/docs/API_REFERENCE.md) |
| PlatformIO setup | [platformio.ini](../atlas-rekabit-gateway/v0.1.0/platformio.ini) |
| C++ library | [AtlasRekaBit](../atlas-rekabit-gateway/v0.1.0/lib/AtlasRekaBit/) |
| ROOT RT0 firmware | [Experimental profile](../atlas-rekabit-gateway/v0.1.0/src/root_main.cpp) |
| Encoder extension | [Engineering proposal](../atlas-rekabit-gateway/v0.1.0/docs/ENCODER_INTEGRATION.md) |
| Verification | [Acceptance checklist](../atlas-rekabit-gateway/v0.1.0/docs/ACCEPTANCE.md) · [Host test results](../atlas-rekabit-gateway/v0.1.0/docs/HOST_TEST_RESULT.txt) |

## Architecture and scope

- **micro:bit V2 (nRF52833):** Arduino application processor, native hardware wrappers and H2zero NimBLE communications.
- **REKA:BIT (PIC16F1827):** factory motor, servo and power-management firmware accessed over I²C; no PIC reflash needed.
- **PlatformIO:** primary development environment.
- **ROOT RT0:** separate experimental transport profile, with motor actuation disabled by default.
- **Future extension:** optical wheel encoders and closed-loop motor control, subject to Cytron cooperation, firmware access and physical validation.

## Release status

v0.1.0 is an engineering preview. Host protocol tests passed; embedded build, physical hardware, BLE and ROOT IDE compatibility have not been validated. Native micro:bit feature coverage is partial. Encoder acquisition and closed-loop control are proposed, not implemented. Consult the release README and acceptance checklist before connecting actuators.

## Provenance

The original release was archived in [commit 557bbe8](https://github.com/RandoSY/project-atlas/commit/557bbe8be14463846e28270e13785d68545f6741). The Extension SDK name is the forward-looking project identity; the existing Gateway package and source identifiers are preserved for reproducibility.

[MIT license](../atlas-rekabit-gateway/v0.1.0/LICENSE) · [Upstream sources](../atlas-rekabit-gateway/v0.1.0/docs/SOURCES.md)

## Open Motion Firmware — PIC16F1827

[Independent firmware engineering preview v0.1.0](open-motion/v0.1.0/) · [Download ZIP](open-motion/v0.1.0/ATLAS-Open-Motion-Firmware-v0.1.0.zip?raw=true) · [Programmer's User Guide (PDF)](open-motion/v0.1.0/docs/Programmers_Guide.pdf)

Portable C99 register and motion-control core, dual quadrature encoders, PI velocity control, watchdog and fault handling, XC8 bench reference source and Arduino host helper. Desktop tests pass. **Not a drop-in REKA:BIT firmware image**: XC8 build, physical outputs, board pin mapping and power protection remain unverified or unimplemented. Do not flash the factory PIC. See the included validation plan.
