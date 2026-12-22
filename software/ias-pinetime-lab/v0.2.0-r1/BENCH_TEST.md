# IAS PineTime Emulator v0.2.0-r1 — bench test and acceptance procedure

**Distribution:** 0.2.0-r1. **Firmware/BLE protocol:** 0.2.0. Verify both identifiers in console and reports; use the revised source/ZIP, not the historical original archive. The Windows COM5/CH340 board documented in docs/bench-record-2026-12-22.md uses `esp32c3_uart`; choose the environment and COM port appropriate to your own board.

**Purpose:** Stage B hardware-in-the-loop test of the IAS PineTime Python collector and eventual Rust collector. The earlier IAS Stage A test runs without BLE; this package does not replace Stage A. All tests below are isolated lab tests of synthetic data, not measurements of a person.

## Test record

Record distribution revision and firmware protocol separately, date/time, Windows/Chrome version, ESP32-C3 board variant, firmware environment and build SHA-256, Raspberry Pi OS version, Pi total RAM and baseline MemAvailable, genuine watch firmware version (if available), and whether each result is pass, fail, not tested, or blocked. Save reports and observed values, never just expected values.

### B1 – Build and establish USB communication (Windows)

Follow README first. In the PlatformIO terminal:

```powershell
pio run -e esp32c3_supermini
pio device list
pio run -e esp32c3_supermini -t upload --upload-port COM7
pio device monitor --port COM7 --baud 115200
```

Substitute your actual COM port. Expected: build SUCCESS, esptool writes/verifies image, and a prompt or boot message from the board. Enter:

```text
help
status
reset
status
```

Expected: help list; STATUS JSON including synthetic=true, profile=manual, hr=72, battery=85, steps=1000, motion=[0,0,1024], and live heap. Save a copy as your B1 report. Ctrl+C exits monitor. If native USB port is lost after reset, check Device Manager and re-run pio device list.

### B2 – Chrome BLE and Web Serial console

Double-click Start-IAS-Console.cmd. Chrome opens http://127.0.0.1:8765/web/; if not, enter this URL yourself. If no Bluetooth chooser appears, verify the latest desktop Chrome, Bluetooth LE adapter enabled, and secure loopback origin. If USB chooser has no COM port, check Device Manager and close other serial terminals.

Click Connect USB, select ESP port. Expect USB verified (a positive synthetic identity handshake, not simply an open port). Connect BLE and select InfiniTime-IAS-EMU. Expected: BLE connected; 4/4 subscribed; 72 BPM, 85%, 1000 steps, 1.00 g magnitude; default XYZ 0,0,1 g. Four streams should arrive within 12 seconds (the battery interval is 10 seconds). Inspect valid count and export a log.

Use the GATT inspector. Expect an application-profile match for the services and characteristic properties exposed by Chrome (12/12 if all expected attributes are exposed). It cannot establish complete ATT/GATT equivalence; note every difference and compare with B5. Disable/disconnect other BLE clients. A real watch or emulator already connected elsewhere may not appear.

### B2A – Automated functional test and downloadable evidence

Use **Bench test → Run Bench Test** with the default emulator connected on both interfaces. Or use **Start demo** before connecting anything. The virtual links produce reports labeled DEMO. The 18 functional checks cover a randomized USB-to-BLE step challenge, baseline payloads, HR, low and recovered battery, signed motion, counter boundaries, paused HR plus snapshot and resumed HR, four rejected malformed notifications with recovery, three activity profiles and the exact invalid count. The test stops at the first failed expectation. Use the error and JSON trace to diagnose it. Stop cancels the sequence and attempts a working reset. If a device disappears, check the reported cleanup state and reconnect manually.

**Download HTML report** saves a printable summary. In Chrome use Ctrl+P for PDF. **Download JSON** saves metadata, individual checks, instrument status, recent heap data, minute samples during endurance, and up to 1,000 trace events. Save both before the next run or reload. GATT visibility is informational. Demo results exercise only the application. Full hardware acceptance also requires manual checks below.

For each channel, only a decoded, valid notification updates stream age. A snapshot may show a value while the stream is stale. The stale threshold is three nominal periods with a 1.5 s minimum. A gap counts once per stale episode. The browser uses current USB periods if available and defaults otherwise. The table reports average valid notification frequency between first and last valid arrivals. Forced changes also send packets. Clear log resets packet counts, samples, freshness and the trace. A new connection starts a new measurement session.

**Endurance plans** run walking telemetry for 30 minutes, 24 hours or 72 hours. Leave Chrome in front, the PC powered and awake, and both connections open. A polling delay above 15 seconds stops the run as unreliable. Each channel must remain active with no gaps, no malformed packets and at least 80% of nominal arrivals. A nonincreasing sequence of 13 heap samples with a loss over 8192 bytes triggers a warning and fails the endurance heap check. This heuristic is a reason to investigate. A stable trend cannot rule out every leak. The JSON retains the latest 720 heap samples plus minute summaries. Use Pi collection for unattended OS-level memory measurements.

### B3 – Exercise the simulator exclusively on the bench

Leave USB and BLE connected in Chrome. Choose Emulator control. Commands can be sent with the controls or the serial command field. Navigate back to the telemetry or packet log tabs to observe results. A command which publishes immediately may send other valid channels as well. Times below are approximate, not hard guarantees from Windows scheduling.

| ID | Commands / stimulus | Expected result |
|---|---|---|
| B3.1 | reset; set hr 75 | HR 75; payload 00 4B |
| B3.2 | set battery 85 | 85%; payload 55 |
| B3.3 | set steps 1000 | 1000; payload E8 03 00 00 |
| B3.4 | set motion 0 0 1024 | 1.00 g; payload 00 00 00 00 00 04 |
| B3.5 | set motion -1024 512 0 | X=-1.00, Y=0.50, Z=0.00 g; magnitude ≈1.12 g; payload 00 FC 00 02 00 00 |
| B3.6 | set battery 10; then 85 | 10% and recovery to 85%; raw 0A then 55 |
| B3.7 | pause hr; wait ≥5 s | HR notification age increases; other channels continue; read snapshots still returns HR. No fabricated change. |
| B3.8 | resume hr | Valid HR notifications resume within approximately one HR period. |
| B3.9 | invalid hr | One bad payload 01; invalid count increments; last valid HR retained; normal next notification. |
| B3.10 | invalid battery; invalid steps; invalid motion | Payloads 65, 00 00 00, 00 00 00 00 00; each rejected. Correct values are retained. |
| B3.11 | reset; profile walk | Step counter increases by about 90 in 60 seconds; mock HR varies around 90–94; moving axes. |
| B3.12 | profile exercise | Approximately 120 steps/min; mock HR 120–124; larger motion. |
| B3.13 | profile idle | Steps cease increasing; 72 BPM; Z=1 g. |
| B3.14 | set steps 4294967295; profile walk | Cumulative counter saturates, does not wrap; set steps 0 explicitly tests a counter reset. |
| B3.15 | set battery 101; period hr 0 | Invalid arguments rejected, no out-of-range accepted change. |
| B3.16 | drop 10 | Link disconnected; advertisements resume after approx 10 seconds. Manually reconnect Chrome. |
| B3.17 | radio off; wait; radio on | Device unavailable until explicitly reenabled; then reconnect. |
| B3.18 | reset; status | Manual values/periods restored; live heap and event counters shown. |

To finish, export the GATT JSON and diagnostic log. Close/disconnect BLE in Chrome before the Pi test. Keep USB connected for remote control. Do not use the reference advertising name near production collectors.

### B4 – Independent GATT/telemetry CLI on Windows or Linux

Chrome must not be BLE-connected to the ESP. Keep USB if you want stimulus control.

Windows PowerShell (from project root):

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
.\.venv\Scripts\python.exe tools\ble_probe.py scan --seconds 10
.\.venv\Scripts\python.exe tools\ble_probe.py inspect --address AA:BB:CC:DD:EE:FF --seconds 15 --strict --require-notifications --output emulator-gatt.json
$LASTEXITCODE
```

Replace address with the actual scan address. Choose a new output filename each run. Expected strict exit code 0 when application services and properties match, all four readable payloads decode and all four deliver valid notifications; otherwise exit code 1. Strict mode also fails on any invalid notification or subscription error even when valid packets preceded it. A Windows OS cache or hidden attributes can cause differences; preserve report and cross-check on Linux. Do not expect the same handles on the genuine watch.

Pi/Linux equivalent (Python 3 and BlueZ, install python3-venv if needed):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python tools/ble_probe.py scan --seconds 10
.venv/bin/python tools/ble_probe.py inspect --address AA:BB:CC:DD:EE:FF --seconds 15 --strict --require-notifications --output emulator-gatt-pi.json
echo $?
```

### B5 – Optional verification against genuine PineTime

With the genuine watch running **InfiniTime 1.16.1**, disconnect phone/other client. Inspect it independently with the CLI (omit --strict initially, and note that actual sensor notification conditions differ). Keep the real watch and emulator logs separate; use a distinctive emulator name. The manifest is version pinned and may not match another firmware release. Compare UUID multiset including characteristic properties, duplicates, and descriptors reported by the OS. Explicitly record missing/extra entries. The named 12 services are application-level; standard GAP/GATT services created by the host stack need separate inspection. The presence of a service or successful read/write does not establish a working feature.

On the Pi, optionally use a second terminal to capture HCI events:

```bash
sudo btmon -w pinetime-emulator-hci.btsnoop
```

Run the CLI or collector in another terminal; Ctrl+C to stop btmon. For an over-the-air observation, use Nordic tools with a supported separate BLE sniffer adapter; an HCI trace is not an over-the-air capture. Compare ADV data, connection events, GATT discovery, CCCDs, read, notifications, pauses and disconnect/reconnect. Do not attempt DFU, file writes or security bypass. Watch firmware automatically-generated handles and security need separate testing. A genuine PineTime is required to claim successful commercial-device interoperability.

### B6 – Integrate the existing IAS Raspberry Pi 5 collector (1 GB RAM)

Use the bundled **pi/** directory on your Pi. The supplied lab collector has no MQTT publishing path. It accepts the distinct-name emulator build marker over BLE and marks rows as emulator or simulated. It refuses an existing database. Leave the production IAS service and database alone. Keep USB connected for control if desired, and disconnect Chrome BLE first.

From the extracted project root on the Pi, run

```bash
cd pi
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
free -h
bluetoothctl show
.venv/bin/python ias_pinetime.py scan --seconds 10
bash run_endurance.sh AA:BB:CC:DD:EE:FF 180
```

Replace the address with the scan result. The launcher prints unique paths for the SQLite database and JSON report. For inspection substitute that database path below.

```bash
.venv/bin/python ias_pinetime.py inspect --db data/YOUR-FILE.sqlite3
```

For a normal run, reset the instrument before starting and leave its periods at defaults. For longer runs use 1800, 86400 or 259200 seconds in place of 180. Ensure adequate disk space. The Pi and Chrome tests run independently. Pi reports measure valid rates, invalid packets, gaps, offline events, RSS high-water mark, sampled minimum system available RAM and the instrument build when received. A completed stream run fails if a channel never reports, has an invalid packet, crosses the gap limit (3 seconds or 30 for battery), ends stale, or has an offline event. Exit 0 indicates stream PASS. Memory budget is assessed separately. A terminal interruption can leave an incomplete report. Abrupt power loss may leave only SQLite data. r1 uses WAL synchronous=NORMAL and batched commits on telemetry (about two seconds when events continue), status/report/shutdown. Some recent observations may be lost in abrupt power loss; the inserts and occasional commits/checkpoints still run on the event loop. Measure storage latency and stream gaps on the real Pi rather than assuming endurance is solved.

For a separate negative test, run another 180-second trial. After connection, inject B3.7–B3.10 and drop 10 over USB. Expect a failed clean-stream verdict, recorded invalid packets including short motion payloads, an offline event, then new valid notifications after reconnect. The Pi limits stored valid motion samples to one per second by default. Every invalid packet is logged separately. Clear faults before a clean run.

For software-only verification without Bluetooth, use fresh file names

```bash
.venv/bin/python ias_pinetime.py collect --simulate --duration 15 --db sim.sqlite3 --report sim.json
```

### B7 – Pi memory and stability verification

Baseline *before* launching the collector; monitor *during* tests from another SSH window:

```bash
date -Iseconds
free -h
vmstat 5
```

In another window identify collector PID; use the actual number, not 1234:

```bash
pgrep -af 'ias_pinetime.py collect'
PID=1234
ps -o pid,rss,vsz,etime,cmd -p "$PID"
grep -E 'VmRSS|VmHWM|VmSize|Threads' /proc/"$PID"/status
grep -E 'MemAvailable|SwapTotal|SwapFree' /proc/meminfo
```

Capture process RSS, process high-water mark, MemAvailable, and storage use at least every 10 seconds. Example:

```bash
PID=1234
DB=data/YOUR-FILE.sqlite3
while kill -0 "$PID" 2>/dev/null; do
  date -Iseconds
  grep -E 'VmRSS|VmHWM|Threads' /proc/"$PID"/status
  grep -E 'MemAvailable|SwapFree' /proc/meminfo
  du -h "$DB"* 2>/dev/null
  sleep 10
done | tee pinetime-stage-b-memory.txt
```

Check for OOM and space:

```bash
df -h .
sudo journalctl -k --since "1 hour ago" | grep -Ei 'out of memory|oom-kill|killed process'
```

No matching journal output is expected. Use a new database for each independent trial. No arbitrary services should be stopped to make the test pass. Proposed lab targets (not measured on your Pi): collector peak RSS ≤100 MiB, system MemAvailable ≥150 MiB, no OOM, no sustained swap-in/out or unbounded RSS trend. Compare against your loaded IAS baseline; refine budget based on real results. On Linux VSZ is not actual physical RAM usage; focus on RSS/HWM and system MemAvailable. The first vmstat output is a since-boot average; examine later rows for sustained swapping.

After B6 succeeds, run 30 minutes and then an optional 72-hour isolated test (`--duration 1800`, then `--duration 259200`, if storage and interruption handling permit). Use unique DB files, monitor free storage and sampling rates, run outage tests separately, document RSS drift, record loss and recovery. ESP compile-time RAM is not the Pi's RAM budget; inspect ESP live heap with serial status separately. The C3 static application RAM reported by PlatformIO is ~23.8 kB; the Pi's memory must be measured on the node itself.

### B7A – Settings persistence and log reset

In manual mode set HR to 87 and the HR period to 1500 ms. Save to flash, then pause HR and reboot. Reconnect USB and BLE. HR should be 87, period 1500 and notifications active. Choose Forget saved, reset and reboot. Verify 72 BPM and 1000 ms. While paused on all channels, clear the log and verify packet totals reset to zero. New USB status messages may still appear. Restore normal operation with reset and radio on.

### B8 – Sign-off

Record each result with observed output, deviations, and timestamp.

- [ ] Firmware built and uploaded on the Windows PC.
- [ ] Chrome USB handshake and the four BLE data streams.
- [ ] All reference application services inspected and differences recorded.
- [ ] Fault cases B3.1–B3.18 pass or explained.
- [ ] Independent CLI JSON reports saved.
- [ ] Real PineTime comparison (if available).
- [ ] Bundled lab collector tested in isolated database with MQTT disabled.
- [ ] Memory report, baseline, peak RSS and minimum available RAM recorded.
- [ ] Long-run stability check.
- [ ] Rust transition acceptance criteria agreed.

Passing C3 emulator tests establishes a reproducible software/communication baseline. It does not validate watch sensor accuracy, true battery endurance, medical interpretations, clinical alarms, or clinical readiness.
