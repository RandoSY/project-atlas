<p align="center">
  <img src="assets/atlas-rt0.svg" width="640" alt="ATLAS RT0 — DIY Motor:bit robot following a square path">
</p>

# ATLAS RT0 • DIY Motor:bit edition • 0.3.0 experimental
Open **START_HERE.html** locally for the illustrated guide. See **EXECUTIVE_SUMMARY.md** for engineering scope and **AGENTS.md** for workstation continuation.

## The hardware behind the square

The **ELECFREAKS Motor:bit EF03406** connects the micro:bit V2 to two geared DC motors. The micro:bit runs the Root BLE interface and decides how each wheel should move. The Motor:bit’s TB6612 driver supplies the current to turn the motors. No second programmable motor controller is needed.

<p align="center">
  <a href="https://shop.elecfreaks.com/products/elecfreaks-micro-bit-motor-bit">
    <img src="https://shop.elecfreaks.com/cdn/shop/files/pc_f4496611-09d8-480c-804c-b66ffe5df084_1400x.png?v=1748601682" width="460" alt="ELECFREAKS Motor:bit EF03406 expansion board for the BBC micro:bit">
  </a>
  <br>
  <em>Motor:bit expansion board. Product photograph courtesy of <a href="https://shop.elecfreaks.com/products/elecfreaks-micro-bit-motor-bit">ELECFREAKS</a>. Check your board revision against the V1.6 reference before wiring.</em>
</p>

### Electrical interface

With power off, seat the micro:bit in the edge connector. Connect the left motor to **M1** and the right motor to **M2**. The board already routes the speed, direction and buzzer signals internally.

| Motor:bit connection | micro:bit edge pins | What the signal does |
| --- | --- | --- |
| M1 · left wheel | P1 speed, P8 direction | Pulse-width modulation (PWM) sets the drive duty cycle. P8 selects the direction. |
| M2 · right wheel | P2 speed, P12 direction | Independent control lets the wheels turn in opposite directions for a pivot. |
| Onboard buzzer | P0 | A pulse train produces a tone. |
| External I²C header | P19 clock, P20 data | Optional sensors share these two lines. The onboard accelerometer and compass use a separate internal bus. |

**Before applying motor power**, check the motor voltage and stall current. ELECFREAKS specifies a 6–12 V board input and a maximum of 1.2 A per motor channel. The motors must also be rated for the chosen supply. Set the switchable sensor headers to **3.3 V** for this project. A 5 V ultrasonic echo needs level conversion before reaching P7.

For the first square, leave the encoders and external sensors disconnected. Start with `BENCH 1` and motor power off. Once the BLE test passes, follow the [illustrated wiring and calibration guide](START_HERE.html) locally to check wheel direction with the chassis raised.

[Board guide](https://wiki.elecfreaks.com/en/microbit/expansion-board/motor-bit-v16/) · [ELECFREAKS motor pin assignments](https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/motorbit.py) · [Project settings](src/settings.h)

## Build and first connection

The default build is a motors-off BLE bench emulator. This source release has passed portable tests. No target firmware image is included. Use a Nordic nRF Connect SDK terminal in the extracted project directory. The recorded workstation installation is v3.4.0. Confirm it is still installed.

    west --version
    west boards | findstr microbit
    .\BUILD.cmd

Check build-log.txt and build/zephyr/zephyr.hex. Copy the HEX to the MICROBIT drive only after a successful build and with motor power disconnected. A new application replaces the previous micro:bit program. Keep a backup. The overlay requests GPIO mode for NFC pads P8/P9, which may change persistent UICR configuration. Review this if you also use NFC. Do not use the Root firmware updater.

## Bench verification
1. Leave BENCH at 1. Use USB only. Open the micro:bit serial port at 115200 8N1. Expect ATLAS-RT0 bench=1 and sensor readings. The first LED test uses one matrix pixel.
2. In a separate Windows terminal with Python 3.10 or later, run the following from the project folder. The radio test requires a Bluetooth LE adapter. Close the browser connection before running it.

       py -m venv .venv
       .venv\Scripts\python.exe -m pip install bleak
       .venv\Scripts\python.exe tools\square.py

3. Save logs/ble-smoke.log. Close the script, then connect the SAM Root Web IDE to ATLAS-RT0. Keep the original ESP32-C3 off to avoid duplicate names. Run LED on/off, then repeat four times with a forward 10 cm block and a right 90 degree block inside the loop. Watch the serial log for alternating 1/8 and 1/12. Each should show accepted=1. Use the IDE's own project stop. Verify reconnect.
4. For the physical build follow START_HERE.html. The initial mechanical test uses the IDE, with wheels raised. For a separate direct BLE trial use tools/square.py --physical and follow its A/Enter prompt. It commands motion. Never run the bench script with a live, armed chassis. A successful radio test checks replies, not floor geometry.

## If something fails
- Missing west or board target — open a terminal for the installed SDK in VS Code. Confirm ZEPHYR_BASE and the board list. Check the first error in build-log.txt. No separate Arduino core is required.
- Board failure -1 means a GPIO/PWM/I2C device was unavailable. -2 through -4 cover direction/buttons, PWM and bumpers. -5 through -8 cover interrupt registration, encoder inputs, edges and sonar.
- No BLE discovery — verify the boot message, close other BLE clients and check advertising errors. Use a Web Bluetooth capable browser with permissions. Clear stale pairing information if the old ESP32 profile is cached.
- A movement times out — check BENCH, A arming, button B, bumpers, subscription and session log. Physical builds with no battery or light monitor leave those requests unanswered. Capture any request on which the IDE waits.
- Compass valid=0 — verify sensor variant and drivers. The build assumes the Zephyr accelerometer and magnetometer aliases match the board. Check the generated zephyr.dts. Leave COMPASS off until validated.
- Incorrect motor direction — power off and reverse the appropriate motor leads OR toggle its FORWARD setting. Test one wheel at a time.

## Source map
src/main.c owns GATT, BLE session state, command dispatch and optional compass correction. src/root.c contains the portable protocol and motion model. src/board.c owns PWM, sensor polling and GPIO interrupts. src/heading.c computes relative magnetic turns. src/settings.h is the user configuration. app.overlay assigns physical peripherals. tests/RootEngine.h and tests/Config.h are the archived ATLAS ESP32-C3 reference, excluded from the target build. tools/square.py adapts the original ATLAS BLE smoke test.

## References
- [SAM Root BLE protocol](https://github.com/PoweredBySAM/sam-root-ble-protocol), iRobot Corporation, CC BY 4.0 documentation. This independent implementation adapts the documented protocol. ATLAS is unaffiliated with the manufacturer.
- [Motor:bit EF03406](https://wiki.elecfreaks.com/en/microbit/expansion-board/motor-bit-v16/) and [manufacturer motor implementation](https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/motorbit.py)
- [micro:bit schematics](https://tech.microbit.org/hardware/schematic/) and [Zephyr board definition](https://github.com/zephyrproject-rtos/zephyr/blob/main/boards/bbc/microbit_v2/bbc_microbit_v2.dts)
