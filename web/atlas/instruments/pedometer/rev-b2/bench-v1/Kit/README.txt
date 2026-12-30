STEPLAB   /   B2-R1 PRE-FABRICATION CHECK                         v1.0
GY-291 (ADXL345) with one XIAO at a time • 3.3 V • 100 kHz I2C

Allow about 8 minutes per processor after setup. Use the same labeled
module on all three boards. Repeat with several from the intended lot.
Use a multimeter, USB data cable and short jumpers. Secure the wiring
so you can rotate the module without pulling on its pins.

1  LOAD THE SKETCH WITH THE SENSOR DISCONNECTED
Extract the ZIP. In Arduino IDE 2 open GY291_Bench/GY291_Bench.ino.
Use the exact XIAO board definition. Only the core Wire library is needed.
Select the USB port and Upload. Use USB CDC serial at 115200 baud.

XIAO board       IDE board                  D4 SDA       D5 SCL
CH32X035         Seeed Studio XIAO CH32X035 PC19         PC18
ESP32-C3         XIAO_ESP32C3               GPIO6        GPIO7
ESP32-S3         XIAO_ESP32S3               GPIO5        GPIO6

CH32X035 • Use WCH CH32 MCU EVT Boards 1.0.8-dev.4 and Seeed's
XIAO support kit v1.1 from the guide below. Keep 16K bootloader, UF2
and USB CDC. Hold K1 while plugging in for upload. Release K1 and
power up normally for testing. Disconnect SWD since it shares D4/D5.
ESP32 • Use esp32 by Espressif Systems 3.3.7 with USB CDC On Boot
enabled. On S3 use Hardware CDC and JTAG for the onboard USB port.

2  METER CHECK FIRST
Unplug USB before each wiring change. Use only the XIAO USB supply.
Connect XIAO 3V3 to GY-291 VCC and GND to GND. Never use 5V here.
Check module labels and orientation. Header order can vary.
Power up. The sketch will fail this power-only run. Ignore that run.
Black probe to GND. Identify the sensor supply and VDD I/O from the
actual module schematic or continuity tracing with power off. Often
both share the regulator output capacitor. Confirm before probing.
Use accessible pads, not the tiny IC leads. If unknown, mark HOLD.

Measure VCC, sensor VS and VDD I/O. My design screen targets VCC
3.20–3.40 V, VS 2.70–3.40 V and VDD I/O 2.70 V through VS. The chip
itself allows VS 2.0–3.6 V and VDD I/O 1.7 V through VS. The tighter
screen allows margin and flags unusual modules for investigation.
Check the actual pull-ups. For an unshifted bus, SDA, SCL and CS should
be pulled high to sensor VDD I/O. Check SDO has a defined level, low
for 0x53 or high for 0x1D. Use onboard straps if present. If missing,
tie CS to confirmed VDD I/O and SDO to GND for 0x53. If bus pull-ups
are missing, try 4.7 kOhm each to confirmed VDD I/O. Record any added
parts and require equivalent connections in the PCB design.
Do not assume VCC equals VDD I/O. The ADXL345 digital absolute maximum
is the lower of VDD I/O + 0.3 V and 3.9 V. Do not design to that limit.
If pull-ups run to a higher supply, resolve before testing. If there
are level shifters, check each side against its own rail.

3  CONNECT AND POWER CYCLE
Power off. Add D4 to SDA and D5 to SCL. Leave INT1 and INT2 open.
Use no other I2C devices. Power up. Reopen the Serial Monitor if the
port changes. Send ? at 115200. Newlines are ignored. Expect
BOOT OK 0x53 ID E5  (or 0x1D with SDO high).
With the bus idle, remeasure CS, SDA and SCL on the sensor side.
Target within 0.10 V of VDD I/O, and verify that XIAO-side highs
meet that processor's input-high requirement with margin. Check again
for added pull-ups from the controller. Record voltages. A DMM cannot
show overshoot, dips or edge timing. Scope marginal buses.
Repeat for THREE cold starts total, removing USB until power falls to
zero each time. Record every failure. Continue on the third good boot.

4  SIX ORIENTATIONS, THEN FIVE MINUTES STILL
Rest the module flat, component side up. Send F once and hold still
until Accepted. Turn it over and repeat. Then stand it on each of the
four edges, using a nonconductive support. Send F once per position.
The sketch recognizes +X -X +Y -Y +Z -Z in any order. It discards a
stale reading, then averages 100 fresh readings. A duplicate does not
count. If RETRY appears, steady and align the board and send F again.
Persistent rejection warrants investigation. For an easier final
hold, do the four edges first and finish with a flat position.
Immediately after the sixth face, leave it still for five minutes.
Expect progress every 30 seconds. Copy the log, including the final
line. Send ? again to recall the final digital verdict if necessary.
Record loaded VCC and VS during the run. Repeat with each XIAO.

5  DECISION
DIGITAL PASS requires all six faces, no detected transfer or register
errors, and 27,000–33,000 observed updates in five minutes. At ±2 g,
full resolution, about 256 counts = 1 g. A face needs one axis with
absolute mean 205–307 counts, others at most 64, and peak-to-peak
spread at most 40 per axis. Stationary magnitude must stay within
205–307 counts. A 50 ms data-ready timeout or 200 consecutive identical
transitions fails. These are engineering screens, not calibration or
manufacturer guarantees. The rate check cannot rule out every lost sample.
A hang, restart, no final verdict, uncertain voltage, unplanned strap
or any failed cold start means HOLD. Save the original log. Check
power, CS, SDO, SDA/SCL order and USB settings, then repeat from cold.
A failed test can also reflect host timing, vibration or wiring.

Before fabrication compare B2-R1 netlist and actual module pin order,
including mirrored views, power polarity, D4/D5, pull-ups, CS and SDO.
Require all three records to pass with that exact circuit. This test
does not verify PCB routing, interrupts, battery operation, other bus
loads, radio bursts, 400 kHz operation or step-count accuracy. Repeat
on the first assembled board with intended loads and power source.

References
https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL345.pdf
https://wiki.seeedstudio.com/xiao-ch32x035-getting-started/
https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/
https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/
