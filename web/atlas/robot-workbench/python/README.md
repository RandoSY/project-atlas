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
| cutebot | Standard ELECFREAKS CuteBot with micro:bit v2. Create a MakeCode project, add Bluetooth and the ELECFREAKS cutebot extension, remove radio if prompted, and paste firmware/cutebot.ts in JavaScript mode. Set the Bluetooth pairing mode to match your classroom setup, compile and download to the board. | Signed CuteBot motor power percent |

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
