# ATLAS micro:bit V2 / REKA:BIT Gateway

**0.1.0 — engineering preview • 2026-12-14**

A PlatformIO-first Arduino C++ library for the BBC micro:bit V2 (nRF52833) and Cytron REKA:BIT (factory PIC16F1827 firmware). The library reimplements the published MakeCode host API, not the PIC firmware. No PIC programmer or firmware replacement is required.

## Start here

1. Read `docs/Programmers_Guide.pdf` or its editable Markdown source.
2. Install VS Code, PlatformIO IDE and Git. Extract the archive; open this folder (the one containing `platformio.ini`).
3. Disconnect all actuators and any body-connected sensors. Connect the micro:bit by USB. Start with `pio run -e native_only`, then `pio run -e serial_only`, then `pio run -e gateway`. Inspect errors before upload.
4. Use `pio run -e serial_only -t upload` if the board's upload method works. Otherwise copy `.pio/build/serial_only/firmware.hex` to the `MICROBIT` drive if generated. Open `pio device monitor -b 115200`, newline termination, and send `HELP` and `STATUS`.
5. Follow the staged acceptance checklist. The BLE example uses Nordic UART Service, advertised as `ATLAS-REKA`.

## Layout

- `lib/AtlasRekaBit/src/`: protocol, REKA:BIT and native micro:bit wrappers.
- `src/main.cpp`: USB/BLE demonstration console.
- `examples/`: small standalone sketches; copy one over `src/main.cpp` after backing it up.
- `tests/`: desktop mock protocol tests; `python tests/run_host_tests.py` with g++ on PATH.
- `docs/`: programmer's guide, API/register map, acceptance checklist and test result.

## Release limitations

Host protocol tests passed. Actual PlatformIO ARM compile, upload, BLE, timing, RGB channel ordering and physical board behavior are **not validated** here. Dependencies require internet on the development PC. The n-able platform follows its upstream `latest` branch; save the resolved version after a successful build. Published MakeCode functions have corresponding C++ functions, but hidden PIC internals and reserved threshold encodings are not known. Native features are a subset of MakeCode runtime features: LSM303AGR only, raw sensor axes, resistive touch helper, cooperative display/speaker, no calibrated compass, capacitive touch, light level, die-temperature, radio or gesture runtime. The example console intentionally does not accept BLE motor/servo commands. No clinical or body-connected acquisition claims.

Upstream: [Cytron MakeCode extension](https://github.com/CytronTechnologies/pxt-rekabit), [H2zero PlatformIO platform](https://github.com/h2zero/platform-n-able), [n-able Arduino](https://github.com/h2zero/n-able-Arduino), [NimBLE-Arduino](https://github.com/h2zero/NimBLE-Arduino). See `LICENSE` and `docs/SOURCES.md`.

## ROOT RT0 integration

`pio run -e root_rt0` builds the separate experimental ROOT transport profile (target build not yet validated). This is not the ASCII BLE UART firmware. Motors are disabled by default; wheel encoders and closed-loop movement are not implemented. See `docs/ENCODER_INTEGRATION.md` for the Cytron engineering request and proposed interface. See `src/root_main.cpp` for supported and unsupported commands.
