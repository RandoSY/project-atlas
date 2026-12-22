# IAS PineTime BLE Laboratory — Bench Test Record (2026-12-22)

Structured per the test-record requirements in [BENCH_TEST.md](../BENCH_TEST.md). All emulator data is **synthetic**. This portable r1 copy redacts the physical board addresses; the pinned original record remains archived. Do not combine with production IAS records.

## Environment & Hardware

| Field | Recorded Value |
|---|---|
| Date / time | 2026-12-22 (America/New_York, UTC-05:00) |
| Windows OS version | `Microsoft Windows NT 10.0.26300.0` |
| Chrome version | `159.0.8154.113` |
| ESP32-C3 chip / revision | `ESP32-C3 (QFN32) (revision v0.4)`, 40 MHz crystal |
| Flash | 4 MB embedded flash (XMC, Manufacturer `20`, Device `4016`, DIO @ 40 MHz) |
| USB-UART bridge & port | External `USB-SERIAL CH340` (`VID:PID 1A86:7523`, `COM5`) |
| Base MAC / BLE MAC | `[LAB DEVICE ADDRESS REDACTED]` / `[LAB DEVICE ADDRESS REDACTED]` |
| Prior factory firmware | ESP-AT `2.4.0` (`module_name:MINI-1`, `www.sparkleiot.com`, ESP-IDF `v4.3.2-553-g588436db47-dirty` bootloader) |
| PlatformIO environment | `esp32c3_uart` (required for external CH340 UART bridge; do not use `esp32c3_supermini`) |
| Firmware version / build string | `0.2.0` / `esp32c3_uart Dec 22 2026 13:38:55` (updated from initial `13:14:26` build) |
| `firmware.bin` SHA-256 | `76141D4F4F9EF813E0A85E2FB96D4029FF41423AB53FD6794C15C413035CB17E` |
| Raspberry Pi OS / RAM / MemAvailable | Not tested yet |
| Genuine PineTime firmware version | Not tested yet |

## Acceptance Checklist Status (B1–B8)

| ID | Procedure | Status | Observed Evidence / Notes |
|---|---|---|---|
| **B1** | Build & USB communication (`COM5`, 115200) | **PASS** | Built `esp32c3_uart` (RAM `23,668 B` / 7.2%, Flash `510,112 B` / 38.9%) and uploaded @ 460800 baud (19.66 s; all 4 flash regions hash-verified, hard reset via RTS). Live `status` returned `OK` with `synthetic:true`, `firmware:"0.2.0"`, `build:"esp32c3_uart Dec 22 2026 13:38:55"`, `hr:72`, `battery:85`, `steps:1000`, `motion:[0,0,1024]`, `radio:true`, `heap_free:225260`, `heap_min:225148`, `uptime_ms:16691`. |
| **B2** | Chrome BLE & Web Serial console | **PARTIAL** | **BLE PASS (initial `13:14:26` build):** Connected via `http://127.0.0.1:8765/web/` to `InfiniTime-IAS-EMU`; 4/4 subscribed, 93 valid / 0 invalid packets; values `72 BPM`, `85%`, `1000` steps, `1.00 g` (`X 0.00, Y 0.00, Z 1.00`); mean Hz `hr 1.000`, `battery 0.100`, `steps 1.002`, `motion 5.009`; 0 gaps. **Pending:** reconnect Chrome after `13:38:55` flash, connect USB (`COM5`), verify GATT inspector service count (target 12/12 visible), and export logs. |
| **B2A** | Automated 18-check functional run (hardware) | **NOT TESTED** | Requires both Chrome USB and Chrome BLE verified on the default instrument. |
| **B3** | Manual signal & fault checks (B3.1–B3.18) | **NOT TESTED** | Pending USB + BLE Chrome session. |
| **B4** | Independent CLI `ble_probe.py --strict` | **NOT TESTED** | Disconnect Chrome BLE before running. |
| **B5** | Genuine PineTime (`InfiniTime 1.16.1`) comparison | **NOT TESTED** | Optional watch comparison pending. |
| **B6** | Pi 5 isolated collector (180 s clean & fault runs) | **NOT TESTED** | Collector fixes applied and unit-tested (10/10 PASS on Windows); physical Pi 5 run pending. |
| **B7** | Pi 5 memory budget & endurance (30 m / 24 h / 72 h) | **NOT TESTED** | Pending Pi 5 execution. |
| **B7A** | NVS settings persistence (`save` / `forget`) & log reset | **NOT TESTED** | Deliberately not executed during B1 verification so NVS remains clean. |
| **B8** | Sign-off | **OPEN** | Pending B2 completion and B2A–B7A results. |

## Raw B1 Serial Handshake Output (`COM5`, 115200 8N1)

```text
STATUS {"synthetic":true,"firmware":"0.2.0","build":"esp32c3_uart Dec 22 2026 13:38:55","uptime_ms":16691,"name":"InfiniTime-IAS-EMU","reference":"1.16.1","address":"[LAB DEVICE ADDRESS REDACTED]","profile":"manual","radio":true,"connected":false,"subscribed_mask":0,"paused_mask":0,"fault_mask":0,"hr":72,"battery":85,"steps":1000,"motion":[0,0,1024],"period_ms":[1000,10000,1000,200],"notify_accepted":[0,0,0,0],"notify_failed":[0,0,0,0],"connections":0,"disconnections":0,"discarded_writes":0,"heap_free":225260,"heap_min":225148}
OK
```

## Notes & Deviations

- Opening `COM5` via a CH340 USB-UART bridge can briefly pulse DTR/RTS and reset the ESP32-C3 depending on host serial driver settings; during Chrome bench setup, reconnect **BLE** after **USB** if the board resets on port open.
- Earlier initial flash (`esp32c3_uart Dec 22 2026 13:14:26`) was superseded by `13:38:55` after applying the code-review fixes recorded in [CHANGELOG.md](../CHANGELOG.md).
- Keep `COM5` closed in other serial terminals when using Chrome Web Serial or PlatformIO upload.
