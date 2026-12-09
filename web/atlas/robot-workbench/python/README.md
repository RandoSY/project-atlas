# ATLAS Python Robot Workbench

Open the [ATLAS workbench](https://randosy.github.io/project-atlas/atlas/robot-workbench/), select an adapter and load a lesson. Run example data before connecting. Example CSV rows are labeled. A physical run needs a Bluetooth-equipped computer and a compatible browser such as desktop Chrome or Edge. The browser downloads Pyodide 0.27.7; the desktop example runner works offline with Python 3.11+ and its standard library.

## Desktop quick start

Extract the whole kit. Open a terminal in its python folder. On Windows use `py -3.11` (or your newer Python) in place of `python` if needed.

```sh
python runner.py examples/silverfish.py --csv example.csv
python runner.py examples/benchmark.py --model xrp --csv example-xrp.csv
python -m venv .venv
```

Activate with `.venv\Scripts\activate.bat` in Windows Command Prompt or `source .venv/bin/activate` on Linux/macOS. Then:

```sh
python -m pip install -r requirements.txt
python runner.py examples/survey.py --model rt0 --live --csv survey.csv
```

If several peers are found, rerun with the displayed `--address`. Only run local Python files you trust. Disconnect other apps first. Trial records include source, model and host time. Root sensor packets also provide robot time. The browser and CLI load the same atlas_robot.py module and lessons.

## Robot adapters

| Profile | Transport and installation | Drive demand |
|---|---|---|
| rt0 | Stock Root BLE. Hold its yellow button about three seconds. Connect and run Sensor survey before motion. | 100 corresponds to 100 mm/s |
| alvik | Vendor MicroPython and arduino_alvik on Nano ESP32; install aioble. Upload firmware/bridge.py and alvik_main.py to the board with Arduino Lab for MicroPython or mpremote. Run alvik_main.py. | Percentage of Alvik wheel-speed range |
| xrp | Use XRPLib and the MicroPython build matching your specific XRP board. Install aioble. Upload bridge.py and xrp_main.py and run xrp_main.py. | Normalized XRPLib motor effort |
| cutebot | Standard ELECFREAKS CuteBot with micro:bit v2. Build the included Arduino sketch using the steps below. | Signed CuteBot motor power percent |

### Arduino IDE on micro:bit v2 (nRF52833)

1. In Arduino IDE Preferences, add the Boards Manager URL https://h2zero.github.io/n-able-Arduino/package_n-able_boards_index.json . Install h2zero’s Arm BLE board package and select **BBC micro:bit V2**.
2. In Library Manager install **NimBLE-Arduino by h2zero, version 2.5.0**. Open **firmware/AtlasCuteBot/AtlasCuteBot.ino** from the extracted kit. For a prebuilt image, extract firmware/AtlasCuteBot.ino.hex from the kit and copy it to a stock micro:bit v2 MICROBIT drive. It was compiled with Arduino CLI 1.2.2, n-able core Git tag 0.4.0 and NimBLE-Arduino 2.5.0. Compilation passed; hardware validation is pending. To build from source on a standard DAPLink micro:bit select **No bootloader** in the board options and Verify. Use Sketch → Export Compiled Binary, then copy the application .hex onto the MICROBIT drive. Keep a copy of the previous application if you plan to restore it.
3. Power the standard CuteBot base, select CuteBot in ATLAS, and connect to **AT-cutebot**. The adapter uses the external I²C bus (P20 SDA, P19 SCL), motor controller 0x10 and board-side pulse timing. Check direction with wheels lifted.

This follows the Arduino framework and BLE library choice in [Randall Young’s FFT heart-rate simulator](https://github.com/RandoSY/FFT-HRM-Simulator-Microbit-V2/blob/main/platformio.ini). Its original build configuration uses PlatformIO; this kit supplies an Arduino IDE sketch.

For MicroPython boards that have network access, install aioble with `import mip; mip.install("aioble")`; alternatively use `mpremote mip install aioble` over USB. Keep a copy of your existing program. The named adapter files can be run manually without replacing main.py. On a new board, check wheel direction with wheels lifted before measuring on the floor. Hardware and firmware pairing/performance are unverified. Stock Alvik/XRP firmware alone does not implement this workbench service. Model identity is checked before a bridge lesson starts.

## Common Python interface

A lesson defines `async def main(robot)`. Use `await` for each operation, one at a time. `robot.model` identifies the adapter. All four support `drive(left,right,ms)`, `stop()`, `wait(ms)`, `identify()` and `log(dict)`. The timed exercise accepts signed integer demand −100..100 and 1..2000 ms. The three bridge firmwares bound the pulse on board; Root uses a host timer. A wireless stop depends on an active link. Robot.stop() sets both wheels to zero. Host scheduling and BLE latency affect pulse length. Measure the actual travel independently. On bridge disconnect the firmware commands zero drive. Only one controller should own the connection.

Root also supports `read("light"|"accel"|"battery"|"pose")`, `move(mm)`, `turn(clockwise_degrees)`, `pen(True|False)`, `led(r,g,b)`, `tone(hz,ms)`, and `packet(device,command,payload,reply=True)` for documented RT0 packets. Light returns Timestamp, Left, Right (0–1000). Accel returns Timestamp, X, Y, Z (milli-g). Battery returns Timestamp, Voltage (mV), Percent. Pose reports Timestamp, X, Y (mm), Heading (tenths of a degree) where supported. The advanced Root workbench adds touch/bumper events, packet trace and JavaScript. Pose is an estimate. Per-wheel ticks, raw gyro readings and motor amperage have no documented Root BLE getter. Python example mode supplies deterministic fixtures; it has no physical pose measurement.

## Bench acceptance

1. Run three timed trials with example data. Export the CSV. Repeat with the intended physical adapter and confirm its identity.
2. Mark a starting line and measure forward travel and sideways offset after each pulse. Reposition before each trial or use separate endpoint marks. Demand percentage is comparable as a command, not as speed.
3. Root silverfish: shine the lamp from the left, then right. Compare paired readings, turn sign and the pen trace. To draw, lower the pen at the start and raise it at the end of your script.
4. Root physics: record the stationary baseline in several orientations. Use timestamps to measure sample spacing before interpreting transients.
5. Record model, board revision, firmware, surface, battery and measured results alongside the CSV. Stop and test reconnect before a classroom run.

## Sources and independent implementations

- [Root public BLE packet reference](https://github.com/PoweredBySAM/sam-root-ble-protocol), [manufacturer SDK](https://github.com/iRobotEducation/irobot-edu-python-sdk), [RootDocs and image license](https://github.com/PoweredBySAM/RootDocs). The Root photograph is credited to iRobot under CC BY-NC 4.0; packet descriptions in the advanced dashboard are adapted under CC BY 4.0.
- [WebTigerPython](https://docs.webtigerpython.ethz.ch/root-robot.html) for physical turtle geometry; its distances use centimeters. [Matths' JS adapter](https://github.com/matths/root-robot-ble-javascript) for independent square and touch examples.
- [aiorobot](https://pypi.org/project/aiorobot/), [PyRoot](https://github.com/zlite/PyRoot), [Mogenson's browser editor](https://github.com/mogenson/root-robot-python-web-app). These are comparison resources; their code is not bundled.
- [Arduino Alvik MicroPython drivers](https://github.com/arduino/arduino-alvik-mpy), [XRPLib](https://github.com/Open-STEM/XRP_MicroPython), [ELECFREAKS CuteBot](https://github.com/elecfreaks/pxt-cutebot), [micro:bit BLE profile](https://lancaster-university.github.io/microbit-docs/ble/profile/), [MicroPython aioble](https://github.com/micropython/micropython-lib/tree/master/micropython/bluetooth/aioble).

### CuteBot wall-approach investigation

Standard CuteBot has no wheel encoders. Select CuteBot and **Wall approach · ultrasonic speed**. Face the ultrasonic transducers squarely toward a broad stationary wall, starting about 0.8 m away on a level floor. Mark a chassis reference point with tape. The Arduino firmware captures a stationary baseline, timestamped range samples during a bounded motor pulse, and a final sample after 180 ms of settling. It buffers these on the micro:bit so BLE delivery time does not set the measured speed. Missing echoes are blank in CSV; a lost echo or reading below 200 mm ends the pulse early. The baseline must be at least 350 mm. These checks do not replace supervision.

Measure the final tape displacement and lateral drift. Approach travel is initial minus final wall range. The lesson estimates mean approach speed from the negative least-squares slope of the valid driving readings (at least three). Units are mm/s. Angled travel, turning, poor echoes and an uneven reflector affect this interpretation. Use **Export wall range for motion lab** to create a two-column time_s,range_cm file for the ATLAS Motion Lab importer. The full CSV retains phase, missing echoes, commanded demand and timing. Repeat three times per demand, mark the endpoints, and compare the range-derived displacement against the tape. Use the physical run only after checking a stationary ruler distance and a short wheels-lifted direction test. Synthetic examples model a nominal approach and are labeled in every exported row.

The standard CuteBot's sonar uses P8 trigger and P12 echo. Its motor controller uses I²C address 0x10. See the [ELECFREAKS source](https://github.com/elecfreaks/pxt-cutebot/blob/master/cutebot.ts).

### Extending the fleet

A micro:bit v2 identifies the controller, not the chassis. Reuse AtlasMicrobitBLE.h for advertising, writes, notifications and disconnect signaling; implement wheel output, sensor pins and the stop behavior for the actual chassis. Give each chassis its own identity and profile. The supplied CuteBot sketch targets the standard STM8-based CuteBot; other ELECFREAKS models require verification of their motor controller, pins and sensors. XRP and Alvik similarly retain their own vendor motor drivers. Keep the common timed-drive lesson available across adapters and expose a measurement only when its sensor and units are known.
