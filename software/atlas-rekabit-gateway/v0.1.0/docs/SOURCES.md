# Source audit

Checked 2026-12-14; upstream moving branches are not frozen in this preview.

- Cytron Technologies, pxt-rekabit (MIT, 2021): https://github.com/CytronTechnologies/pxt-rekabit
  - `main.ts`: PIC address 0x08, registers 0–15, write/read transactions, 200 ms power-cycle check.
  - `motor.ts`: channel enumeration, forward/backward register pairs, brake, servo conversion.
  - `rgb.ts`: two P8 NeoPixels, default brightness 25, RGB helpers.
  - `power.ts`: state registers and VIN / 10.
- H2zero platform-n-able: https://github.com/h2zero/platform-n-able — PlatformIO installation, nRF52833/micro:bit V2 support. Board identifier also documented in https://github.com/h2zero/n-able-Arduino/issues/33 (historical issue; not proof latest branch builds).
- n-able variant: https://github.com/h2zero/n-able-Arduino/tree/master/variants/BBCmicrobitV2 — Arduino indices, internal/external Wire buses, speaker clock caveat.
- n-able analog and Arduino headers: https://github.com/h2zero/n-able-Arduino/tree/master/cores/nRF5 — no exposed standard tone API in Arduino.h; analog APIs.
- NimBLE-Arduino 2.3.2: https://github.com/h2zero/NimBLE-Arduino/tree/2.3.2 — pinned callback/API generation. Target linkage untested.
- Adafruit NeoPixel: https://github.com/adafruit/Adafruit_NeoPixel — pinned 1.12.5; timing/platform support unverified on this board.
- micro:bit hardware: https://tech.microbit.org/hardware/ — hardware revision differences, shared pins and onboard devices.

The C++ implementation is a protocol-level adaptation. It does not contain the PIC program or claim to reproduce undisclosed firmware behavior. The Cytron MIT notice is retained.
