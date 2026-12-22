# Engineering validation • IAS PineTime BLE Laboratory v0.2.0-r1

**Distribution 0.2.0-r1; firmware protocol 0.2.0.** The reviewed firmware, GATT manifest and generated C++ header are byte-identical to the Windows bring-up commit. The earlier build and partial hardware records below apply to those exact source files, not a newly flashed r1 board. Verification of the r1 packaging/host software is recorded in [R1_VALIDATION.md](R1_VALIDATION.md).

## Windows validation & updated three-target build (22 December 2026)

Validated on Windows (`Microsoft Windows NT 10.0.26300.0`, Google Chrome `159.0.8154.113`) after applying the review fixes documented in [CHANGELOG.md](CHANGELOG.md).

### Toolchain

- PlatformIO Core `6.1.19`, Espressif32 `6.12.0`, Arduino `2.0.17` (`framework-arduinoespressif32 @ 3.20017.241212+sha.dcc1105b`), NimBLE-Arduino `2.5.0`, `tool-esptoolpy 4.9.0`, `toolchain-riscv32-esp 8.4.0+2021r2-patch5`
- Python `3.14.0`, Node `v22.20.0`, `g++ 16.2.0` (MinGW-W64)

### Updated three-environment PlatformIO build

See [docs/platformio-build.log](docs/platformio-build.log) for the refreshed sequential release-verification log. All three targets linked cleanly (run one PlatformIO command at a time).

| Environment | Static RAM bytes | Application flash bytes | Delta vs. Linux baseline |
|---|---:|---:|---|
| esp32c3_supermini | 23,812 | 507,632 | RAM +0 B, Flash +116 B |
| esp32c3_uart | 23,668 | 510,112 | RAM +0 B, Flash +108 B |
| esp32c3_reference | 23,812 | 507,544 | RAM +0 B, Flash +136 B |

`.pio/build/esp32c3_uart/firmware.bin` SHA-256: `76141D4F4F9EF813E0A85E2FB96D4029FF41423AB53FD6794C15C413035CB17E`

### Windows native software verification

| Check | Result | Notes |
|---|---|---|
| `python tools/make_profile.py --check` | **PASS** | `include/gatt_profile.hpp` matches `gatt_profile.json` |
| `g++ -std=c++11 -Wall -Wextra -Werror -Iinclude test/native/test_model.cpp` | **PASS** | Zero warnings; includes `save`/`forget` action tests |
| `node test/native/test_web_protocol.js` | **PASS** | Payload decoder and multiset GATT comparator |
| `python test/native/test_probe.py` | **PASS** (2/2) | Strict mixed-stream failure and invalid motion logging |
| `pi/tests` (`unittest discover -s tests`) | **PASS** (10/10) | Zero Windows file-lock errors; includes stale/dup regressions |

### Hardware validation progress

See [docs/bench-record-2026-12-22.md](docs/bench-record-2026-12-22.md) for the full observed test record following [BENCH_TEST.md](BENCH_TEST.md).

- **Verified:** **B1** build, upload (`COM5`, CH340, ESP32-C3 rev v0.4, 4 MB XMC DIO flash), and live `status` handshake (`esp32c3_uart Dec 22 2026 13:38:55`, heap free/min `225,260 / 225,148 B`); **B2 (BLE partial)** live telemetry verified on Chrome over BLE prior to the `13:38:55` reflash (4/4 subscribed, 93 valid / 0 invalid, `hr 1.000 Hz`, `battery 0.100 Hz`, `steps 1.002 Hz`, `motion 5.009 Hz`, 0 gaps).
- **Still open:** B2 Chrome USB (`COM5`) + GATT inspector after reflash, B2A automated 18-check hardware run, B3 manual faults (B3.1–B3.18), B4 independent CLI `ble_probe.py` strict run, B5 genuine PineTime (InfiniTime 1.16.1) comparison, B6–B7A Pi 5 isolated collection / memory budget / NVS persistence / 30 min–72 h endurance, and B8 sign-off.

---

## Original Linux baseline (22 December 2026)

Testing used a Linux host. The Windows launcher and physical links still needed bench verification.

### PlatformIO

PlatformIO Core 6.1.19, Espressif32 6.12.0, Arduino 2.0.17, NimBLE-Arduino 2.5.0. The initial setup ran two builds concurrently and one encountered a directory-creation conflict. The subsequent sequential verification passed. Run one PlatformIO command at a time.

| Environment | Static RAM bytes | Application flash bytes |
|---|---:|---:|
| esp32c3_supermini | 23,812 | 507,516 |
| esp32c3_uart | 23,668 | 510,004 |
| esp32c3_reference | 23,812 | 507,408 |

These are linker measurements. The USB status command shows ESP32 runtime heap. The separate Pi report measures Linux process memory.

### Reproduce software checks

From the extracted project folder on a Linux development host with Python 3.11+, GCC, Node and PlatformIO

```bash
pio run -e esp32c3_supermini -e esp32c3_uart -e esp32c3_reference
g++ -std=c++11 -Wall -Wextra -Werror -Iinclude test/native/test_model.cpp -o /tmp/ias-model-test
/tmp/ias-model-test
python3 tools/make_profile.py --check
node test/native/test_web_protocol.js
python3 test/native/test_probe.py
(cd pi && python3 -m unittest discover -s tests)
```

Passed model encoding, configuration round trip and invalid configuration rejection, timer wrap, limits, cadence, manifest consistency and JS decoding. The two probe/collector regressions check rejection of streams containing both valid and malformed notifications and preservation of invalid motion events during throttling. All eight inherited Python collector tests passed. The command-line lab collector refuses MQTT and prior databases.

Optional integration tests use Playwright with mocked Bluetooth and Web Serial APIs or the built-in local demo.

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 test/browser/mock_check.py
python3 test/browser/demo_check.py
```

IAS_TEST_CHROME can specify a local Chromium executable. The tests ran in headless Chromium with a simulated read event and verified that initial reads produced zero notifications. The stand-alone demo completed 18 checks. The browser downloaded HTML and JSON. The tests also verify operator stop, a cleared log, a shortened 12-second endurance plan and failure when battery data is deliberately broken. The included DEMO reports are output from the program. The mock GATT uses the same manifest as the app, so it only verifies the comparison logic.

### Hardware acceptance remains open

Follow BENCH_TEST.md to check physical USB upload, real BLE timing, Windows browser permissions, flash retention across power cycles, RF outages and reconnection, actual Pi 5 memory and full-duration 24/72-hour trials. The genuine watch still requires independent comparison. The lab telemetry and fault injection are synthetic. Other application services remain limited stubs. An elapsed-time or low-heap warning is diagnostic evidence only.
