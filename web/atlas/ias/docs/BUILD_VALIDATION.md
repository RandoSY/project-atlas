# Engineering validation • IAS PineTime BLE Laboratory 0.2.0

22 December 2026. Testing used a Linux host. The Windows launcher and physical links still need bench verification.

## PlatformIO

PlatformIO Core 6.1.19, Espressif32 6.12.0, Arduino 2.0.17, NimBLE-Arduino 2.5.0. See docs/platformio-build.log for the three-environment verification build. All three linked successfully. The initial setup ran two builds concurrently and one encountered a directory-creation conflict. The subsequent sequential verification passed. Run one PlatformIO command at a time.

| Environment | Static RAM bytes | Application flash bytes |
|---|---:|---:|
| esp32c3_supermini | 23,812 | 507,516 |
| esp32c3_uart | 23,668 | 510,004 |
| esp32c3_reference | 23,812 | 507,408 |

These are linker measurements. The USB status command shows ESP32 runtime heap. The separate Pi report measures Linux process memory.

## Reproduce software checks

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

## Hardware acceptance remains open

Follow BENCH_TEST.md to check physical USB upload, real BLE timing, Windows browser permissions, flash retention across power cycles, RF outages and reconnection, actual Pi 5 memory and full-duration 24/72-hour trials. The genuine watch still requires independent comparison. The lab telemetry and fault injection are synthetic. Other application services remain limited stubs. An elapsed-time or low-heap warning is diagnostic evidence only.
