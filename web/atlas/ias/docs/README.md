<p align="center">
  <img src="docs/ias-pinetime-lab-logo.jpg" alt="IAS PineTime BLE Laboratory" width="760">
</p>

# IAS PineTime BLE Laboratory — v0.2.0-r1 (current release)

**Distribution revision:** `0.2.0-r1` · **Firmware/BLE protocol:** `0.2.0` · **Reference GATT:** InfiniTime 1.16.1.

This release packages the review-led Windows/C3 fixes from source commit `96657c1e9026e0ba6408e13d0b145dc99e7d482a` and adds explicit distribution identification and strict manifest hex validation. Existing `IAS-EMU-01|0.2.0|` firmware remains compatible. See [RELEASE_NOTES.md](RELEASE_NOTES.md). The original v0.2.0 ZIP is historical; use this r1 distribution for new bench tests.

**A reproducible, phone-free, synthetic wearable test instrument for the Independence Assurance System (IAS).** Project ATLAS / IAS; December 22, 2026.

Use an ESP32-C3 SuperMini as an InfiniTime-compatible BLE peripheral on the bench. Test the Raspberry Pi 5 IAS collector independently of availability of a physical watch, and inject repeatable input values and communication faults from a Windows PC. The same ZIP contains a local JavaScript Chrome console, PlatformIO firmware source, GATT manifest, independent CLI probe, bench procedure and illustrated r1 guide.

**This is a lab emulator, not a watch, medical device, clinical simulator, security clone, or 100% behavioral replica.** Do not combine its synthetic data with real IAS records. The Pi 5 needs no smartphone for this test.

## First five minutes

1. Extract the entire ZIP. With Python 3 installed, double-click **Start-IAS-Console.cmd**. Open **Bench test → Start demo → Run Bench Test**. No hardware or browser permissions are needed in demo mode.
2. Expect **18 checks** and a DEMO result. Download the HTML for printing and the JSON for analysis. Historical baseline examples from an automated DEMO run are under docs/; generate fresh r1 reports after launching this console. Report JSON includes distribution_version=0.2.0-r1, firmware_protocol_version=0.2.0. Exit demo to reload. Download before leaving or starting another run.
3. For physical testing, build and flash the distinct-name target below. Choose **Connect USB**, then **Connect BLE** for the same instrument. Run the functional plan first. A unique step-count challenge verifies that a USB command reaches the BLE client. A run overwrites working values and restores factory defaults on completion. Saved flash settings remain intact.
4. For Pi tests, disconnect Chrome BLE. Use the bundled isolated collector. Chrome USB control and heap monitoring can stay connected. The Pi and Chrome cannot both own the BLE connection.
5. Read BENCH_TEST.md for the manual radio tests, Pi report commands, acceptance criteria and long-run operation.

## 1. Hardware and software

- ESP32-C3 SuperMini (4 MB flash board assumed), USB data cable.
- Windows 10/11 PC with Bluetooth LE support, recent desktop Google Chrome, Python 3, VS Code + PlatformIO IDE or PlatformIO Core.
- IAS Raspberry Pi 5, Bluetooth enabled, bundled lab collector in pi/ (Python 3.11+).
- Optional genuine PineTime with InfiniTime **1.16.1** for comparison. Optional Nordic nRF Connect for Desktop or BLE sniffer with compatible dongle.

ESP32-C3 has a RISC-V CPU. The firmware here uses PlatformIO Arduino C++ and NimBLE, not the Nordic SDK. Your existing Nordic tools need not be removed. The real PineTime uses an nRF52832 Arm Cortex-M4F, and InfiniTime's original build uses CMake, Arm GNU toolchain, Nordic nRF5 SDK and FreeRTOS. The reference project describes its toolchain under its documentation; this independent emulator does not need that toolchain.

## 2. Windows quick start

1. Extract this ZIP to a short path, e.g. `C:\IAS\IAS-PineTime-Emulator-v0.2.0-r1`. In VS Code, **File > Open Folder**, select the directory containing `platformio.ini`. Open the PlatformIO terminal. Let PlatformIO download the pinned dependencies on first build.
2. Connect the C3 board. In the PlatformIO terminal:

   ```powershell
   pio --version
   pio run -e esp32c3_supermini
   pio device list
   pio run -e esp32c3_supermini -t upload --upload-port COM7
   pio device monitor --port COM7 --baud 115200
   ```

   **COM7 is an example**; use the port reported on YOUR PC. Type `status` and press Enter. Expect a line beginning with `STATUS {"synthetic":true` and lab identity. If terminal input does not echo, the emulator still accepts Enter-terminated commands. Press Ctrl+C to release the COM port before using the Chrome USB console.

   If PlatformIO is not on PATH, use the VS Code PlatformIO terminal, or install Core with `py -3 -m pip install platformio==6.1.19`. The first build needs internet, subsequent builds can reuse its cache.

3. For Chrome, close the serial monitor and double-click **Start-IAS-Console.cmd**. Or run:

   ```powershell
   py -3 tools\serve_console.py
   ```

   Open [http://127.0.0.1:8765/web/](http://127.0.0.1:8765/web/) in Chrome if not opened automatically. Keep the server terminal running. It serves only loopback; no public web server or external library/CDN is needed. Do not open the HTML directly via file://. Browser BLE and USB permission prompts are normal. Allow only your lab instrument.

4. Click **Connect USB**, choose the ESP32-C3 COM port and wait for the IAS lab handshake. Click **Connect BLE** and choose `InfiniTime-IAS-EMU`. Default manual telemetry: 72 BPM, 85% battery, 1000 steps, X=0, Y=0, Z=1 g. Four subscribed channels are expected. Read values and notifications are separately labelled.
5. Use **Emulator control** to change values, pause feeds, send malformed notifications or force link loss. You can also enter a serial command. Use **GATT inspector** to compare browser-visible service/characteristic UUIDs and properties to the reference manifest. **Packet & serial log** shows timestamped data and exports JSON. See BENCH_TEST.md for a complete acceptance sequence.

Disconnect BLE in Chrome **before** testing with the Pi or the independent CLI, because the emulator supports one connected central. USB control can stay connected to the Windows PC while the Pi is the BLE central. Close Chrome USB before re-uploading.

### Alternate board environments

| PlatformIO environment | Intended configuration |
|---|---|
| esp32c3_supermini (default) | Native ESP32-C3 USB Serial/JTAG, distinctive lab name |
| esp32c3_uart | External USB-UART bridge, Arduino UART serial |
| esp32c3_reference | Native USB; reference advertising name InfiniTime and reference serial string 0 for an isolated comparison |

Reference-name mode never copies a person's BLE address, bonding keys or identity; it uses the ESP's own MAC. Prefer the distinct lab name. When explicitly testing reference-name mode, check the Chrome checkbox permitting reference-name devices and verify against the emulator USB status before choosing it. C3 clone board pinouts and USB implementations vary. If the native COM port does not appear, use a known USB data cable and inspect Windows Device Manager. On typical SuperMini boards, hold BOOT, press and release RESET, then release BOOT to enter ROM download mode. Re-run `pio device list`; upload to the new COM port if it changed. After upload release BOOT and reset if necessary. Only install USB bridge drivers if the actual hardware requires them.

## 3. Architecture

```text
   Windows PC (Chrome)                 Raspberry Pi 5 IAS
         | USB serial 115200                  |
         | controls / faults                  | BLE central
         v                                    v
   +------------------------------------------------+
   | ESP32-C3: deterministic model + BLE GATT server |
   | HR | battery | step counter | acceleration     |
   +------------------------------------------------+
                       ^
                       | BLE (only when Pi disconnected)
                 Chrome diagnostic client
```

The GATT profile is a data manifest; `tools/make_profile.py` generates the checked-in C++ header. Firmware implements read/notify semantics with wire-format values; browser and independent Python probe decode them. This makes the emulator useful for both the Python PoC and later Rust IAS client development. No cloud or MQTT publishing is built into this package.

## 4. Primary telemetry contract

| Service | Characteristic | Payload |
|---|---|---|
| Heart Rate 180D | 2A37 | Flags byte + uint8 BPM with flags=0 (normal emulator output) |
| Battery 180F | 2A19 | uint8 0–100% |
| Motion 00030000-78fc-48fe-8e23-433b3a1942d0 | 00030001-78fc-48fe-8e23-433b3a1942d0 | little-endian uint32 cumulative steps |
| Motion (same service) | 00030002-78fc-48fe-8e23-433b3a1942d0 | little-endian signed int16 X,Y,Z; 1024 counts = 1 g |

All four channels support read/notify. Normal periods: HR 1000 ms, battery 10000 ms, steps 1000 ms, motion 200 ms. Notification timing and automatic profile dynamics are deliberate synthetic stimuli, not measured sensor behavior. InfiniTime may send notifications only on changes or under different conditions. HR=0 represents unavailable; synthetic BPM is not a target for exercise.

The full manifest records 12 application services and 38 characteristic entries, including duplicate Music UUID instances and their property sets. GATT/GAP system services and descriptors created by each BLE stack, handles, pairing/passkey behavior, ATT permissions, advertising details and packet timing may differ. Some OS/browser APIs hide or cache attributes. Non-telemetry application services are structural or volatile RAM-only stubs; file-transfer/DFU/immediate-alert writes are discarded and may be acknowledged by ATT. **Never use the emulator for firmware updates, filesystem operations or to validate another application's watch provisioning behavior.** Secure Connections/Just Works is not the original watch's display-passkey security interaction.

## 5. Serial command reference

Commands are newline terminated, case-sensitive; use the ranges listed. Default profile is manual.

| Command | Function |
|---|---|
| help / status | Command list / JSON status (including heap and counters) |
| profile manual / idle / walk / exercise | Select deterministic synthetic profile |
| set hr 75 | 0–255 BPM; switches to manual profile |
| set battery 85 | 0–100 |
| set steps 1000 | 0–4294967295 |
| set motion -1024 512 0 | Three signed 16-bit raw values |
| pause hr / resume hr | Halt/resume HR notifications; reads remain available |
| pause all / resume all | All four streams (metric names: hr, battery, steps, motion) |
| invalid hr | One malformed notification; normal readable value retained (also battery/steps/motion) |
| period hr 1000 | 100–60000 ms; supports individual channel |
| publish | Send current valid values for enabled subscribed channels |
| drop 10 | Disconnect and suspend advertisements for 10 seconds (1–3600) |
| radio off / radio on | Disable / enable lab BLE link advertising |
| reset | Restore working defaults without changing flash |
| save | Store current profile, HR, battery, steps, axes and periods in NVS |
| forget | Remove saved settings. Working values remain until reset or reboot |
| reboot | Restart board; native USB COM port may reappear |

Automatic profiles restart their waveform at boot. Pauses, outages, fault flags and event counters never persist. Save is explicit to limit flash wear. The default board exposes its synthetic marker, version and build target/time through the BLE serial-number field. Reference-name mode keeps the upstream serial and is excluded from automated runs. Both USB and BLE are required for a physical console run.

USB status counters count successful calls to the BLE stack, not confirmed client receipt. C3 heap is live; compile-time static RAM is not runtime heap. See BUILD_VALIDATION.md.

## 6. File layout

- `platformio.ini`, `src/main.cpp`, `include/`: complete PlatformIO build.
- `gatt_profile.json`: versioned upstream protocol manifest.
- `web/`: HTML, CSS, JavaScript, no external assets/dependencies.
- `Start-IAS-Console.cmd`, `tools/serve_console.py`: Windows launcher/local HTTP server.
- `tools/ble_probe.py`, `tools/requirements.txt`: independent portable Windows/Pi BLE observer.
- `tools/make_profile.py`: regenerate/check C++ manifest.
- `test/native/`, `test/browser/`: model, decoder and mocked-browser tests.
- `docs/example-DEMO-baseline-v0.2.0.html` and matching JSON preserve historical simulated report output; new reports identify r1.
- `pi/`: isolated synthetic collector, endurance launcher, dependencies and regression tests.
- `docs/platformio-build.log`: final three-target cross-build log.
- No prebuilt flashing images: run the pinned PlatformIO build/upload on your PC so the board bootloader, partition table and app are generated together.
- `BENCH_TEST.md`: detailed, ordered test and expected-results procedure.
- `BUILD_VALIDATION.md`: measured build/test results and remaining validation work.

## 7. Reference and licensing

Protocol source, pinned to the upstream 1.16.1 tag:

- https://github.com/InfiniTimeOrg/InfiniTime/tree/1.16.1/src/components/ble
- https://github.com/InfiniTimeOrg/InfiniTime/blob/1.16.1/src/components/ble/NimbleController.cpp
- https://github.com/InfiniTimeOrg/InfiniTime/blob/1.16.1/doc/ble.md
- https://github.com/InfiniTimeOrg/InfiniTime/blob/1.16.1/doc/MotionService.md
- https://github.com/InfiniTimeOrg/InfiniTime/tree/1.16.1/doc
- https://github.com/h2zero/NimBLE-Arduino
- https://registry.platformio.org/platforms/platformio/espressif32
- https://developer.chrome.com/docs/capabilities/bluetooth
- https://developer.chrome.com/docs/capabilities/serial

This is independently written test code using public protocol information, not a port or copied InfiniTime watch firmware. InfiniTime's upstream license and dependent library/toolchain licenses remain applicable to their own respective code. No new public license for IAS source is selected in this package. Review dependencies and distribution obligations if publishing firmware or binaries. No patient/prod data belongs in this archive or its test outputs.
