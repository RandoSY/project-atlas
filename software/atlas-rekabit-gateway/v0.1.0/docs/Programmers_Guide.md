# ATLAS Gateway — Programmer's Guide

Release 0.1.0 | Engineering preview | December 14, 2026

## 1. Purpose and architecture

This package makes the micro:bit V2 plus REKA:BIT an Arduino C++ robotics and laboratory platform. H2zero's n-able core runs on the nRF52833; the PIC16F1827 stays in its factory state and controls two motors and four servos. The micro:bit owns the external I2C controller, two RGB pixels on P8, native sensors and BLE. The objective is functional coverage of the published REKA:BIT MakeCode extension, not a replacement for the entire MakeCode runtime. All published REKA:BIT functions have C++ counterparts (see API_REFERENCE.md); hidden firmware functions are unknown.

## 2. Open and build in PlatformIO

Install VS Code, PlatformIO IDE and Git. Extract the ZIP, then open the directory containing platformio.ini. Dependencies download on the first build. The supplied configuration uses h2zero/platform-n-able's latest branch, BBCmicrobitV2, Arduino, NeoPixel 1.12.5 and NimBLE-Arduino 2.3.2. The board ID is taken from the n-able ecosystem; if upstream changes it, run `pio boards` and inspect installed board JSON. The platform branch is intentionally not pinned; record the successful resolved package versions. Historical toolchain linker reports exist; this release has not compiled on the target in this environment.

```ini
[env]
platform = https://github.com/h2zero/platform-n-able.git#latest
board = BBCmicrobitV2
framework = arduino
monitor_speed = 115200
lib_deps =
    adafruit/Adafruit NeoPixel@1.12.5
    h2zero/NimBLE-Arduino@2.3.2
```

Build in increasing order of complexity:

```text
pio run -e native_only
pio run -e serial_only
pio run -e gateway
```

Connect only the micro:bit to USB first, no external loads. Try `pio run -e native_only -t upload`. If uploader support is not configured, look for `.pio/build/native_only/firmware.hex`; if it is present, copy it to the MICROBIT mass-storage drive. A drive upload should program the nRF52833, not the PIC. Inspect FAIL.TXT on the drive if present. Use `pio device monitor -b 115200` with newline termination. Send `HELP`, then `STATUS`. Close monitor before upload if necessary. The `native_only` environment intentionally never starts the REKA:BIT driver. Repeat with `serial_only` only after the native test passes; `gateway` enables BLE.

## 3. First custom sketch

Copy an example into src/main.cpp after backing up the console. The library is local to the project, so no Arduino Library Manager install is needed. It may be copied to another PlatformIO project's lib directory.

```cpp
#include <Arduino.h>
#include <AtlasRekaBit.h>
using namespace atlas;
RekaBit reka;
MicroBitV2 micro;
void setup() {
  Serial.begin(115200);
  micro.begin();
  if (!reka.begin()) Serial.println("PIC unavailable");
  reka.setRgbBrightness(25);
  reka.setAllRgbPixelsColor(RekaProtocol::rgb(0, 40, 0));
}
void loop() {
  reka.servicePower();
  float volts;
  if (reka.readVin(volts)) Serial.println(volts);
  else Serial.println("I2C read failed");
  delay(250);
}
```

Use bool return values. A false result means failure; a power-state result itself lives in its output parameter. Never infer that a failed stop command has physically stopped a motor. `lastError()` gives InvalidArgument, BusWrite, BusRead or None. It refers to the latest operation and may be overwritten by another operation.

## 4. Actuators and power

`runMotor(MotorChannel::M1, MotorDirection::Forward, 80)` writes a duty value between 0 and 255; this is not a speed measurement. `brakeMotor(MotorChannel::All)` clears both direction registers on both channels. `setServoPosition(ServoChannel::S1, 90)` maps degrees to PIC code 150; 0 and 180 map to 50 and 250. `disableServo(ServoChannel::All)` writes zero to four registers and does not mechanically lock the servo. `stopAll()` does both. Clamp behavior matches the upstream extension; direction changes deliberately clear the other channel before energizing the desired one. Calls are not atomic. Use a mechanical emergency stop or disconnect.

At startup the driver stops actuators and reads the power state. Call `servicePower()` often; it samples about every 200 ms, requests a stop on loss/recovery and optionally resets the MCU when called with true, similar to MakeCode. It cannot guarantee motor stop if the PIC or I2C bus has failed. A power state reading is not a safety certification. The console requires the physical A button held down for USB actuator commands and stops after a 1.5 second command timeout or release. No remote BLE motor commands are enabled. Start unloaded and low speed.

## 5. Native hardware and instrumentation

`MicroBitV2::begin()` initializes the buttons and Wire1 internal bus. `analogEdge(0)` returns raw ADC counts on P0; P1/P2 are also supported. n-able defaults to 10-bit ADC. Measure ADC reference/scale with known non-body-connected signals before converting to voltage. Do not exceed the supply/input rating. `examples/AnalogLogger.cpp` records timestamped CSV samples at approximately 50 Hz; not a precision fixed-rate ADC driver. Use faster buffered acquisition and actual sampling timestamps for spectral analysis.

`beginMotion()` probes LSM303AGR only; `acceleration()` returns sensor-frame g, `magneticField()` microtesla. Other fitted sensor revisions are not supported yet. Compass calibration and axis transformation are not implemented. Microphone enable, raw and peak-to-peak helpers are available; peak-to-peak is a blocking measurement. The 5x5 LED display requires frequent `serviceDisplay()` calls, so long ADC/BLE/serial operations can introduce flicker. `touchGround()` is a resistive contact helper, not capacitive logo sensing. `speakerTone()` is a cooperative square wave; call `serviceSpeaker()` frequently, and verify speaker pin/LF clock setup. No promise of exact audio pitch. Display shares P3/P4/P6/P7/P10; call `displayEnd()` before using them for other functions. Native Arduino GPIO, Wire, SPI, PWM and Serial remain available.

## 6. BLE and USB console

The gateway environment uses H2zero NimBLE-Arduino Nordic UART Service (NUS). Advertised name: ATLAS-REKA. Connect with a BLE UART terminal on Android, subscribe to TX notifications, and send a single short ASCII command in one RX write. USB requires newline; BLE accepts one command per write with optional newline. Responses are newline-terminated; notifications may split into 20-byte chunks. No encryption or authentication is configured; use on a trusted bench only and do not transmit private data. The BLE callback copies RX into an eight-entry FreeRTOS queue; hardware operations run in loop(). Overflow drops writes silently. Serial and BLE share the output stream.

| Command | Example / behavior |
|---|---|
| HELP | List commands |
| STATUS | PIC revision, VIN, flags, buttons, ADC; motion if available |
| RGB r g b | RGB 255 0 0 (both LEDs red) |
| BRIGHT n | BRIGHT 25 |
| PIX x y v | PIX 2 2 1 (matrix pixel on) |
| STOP | Request stop; USB or BLE |
| MOTOR ch signedSpeed | MOTOR 1 -40; channels 1,2,3=all; USB only, hold A |
| SERVO ch degrees | SERVO 1 90; channels 1–4,5=all; USB only, hold A |

NUS service UUID: 6e400001-b5a3-f393-e0a9-e50e24dcca9e. RX: 6e400002-b5a3-f393-e0a9-e50e24dcca9e. TX: 6e400003-b5a3-f393-e0a9-e50e24dcca9e. The C++ library itself does not depend on BLE; you can build your own service with NimBLE-Arduino.

## 7. Register protocol and MakeCode compatibility

The PIC is at 7-bit I2C address 0x08 on external Wire (P19/P20). A read writes a one-byte register index with a repeated start, then requests one byte. A write sends the index and value in a single two-byte transmission. Registers 0x01–04 are servo outputs; 0x05–08 motor direction pairs; 0x0C voltage in tenths of a volt; 0x0D–0F power flags. 0x00 is revision. Threshold registers 0x09–0B are named but their encoding and write semantics are not documented. Do not modify them. P8 RGB is independent of the PIC. Full API and register tables are in API_REFERENCE.md. Use source code as definitive signature reference.

## 8. Bench qualification, troubleshooting and limits

Run `python tests/run_host_tests.py` with a desktop g++ compiler. It validates register writes and reads against a mock, including clamping, channel mapping, direction sequencing, error reporting and servo conversion. It is not an ARM build, a NeoPixel test, a BLE test or an electrical verification. Use ACCEPTANCE.md to record physical results and resolved dependency versions. If compile fails, retain the first compiler/linker error and `pio system info`. If the PIC is missing, inspect orientation, external I2C bus, power and revision; never substitute Wire1. If BLE is unavailable, use serial_only first. If display or speaker timing is poor, reduce blocking work; if sensor ID fails, identify the fitted sensor before adding a driver. If RGB colors are swapped, verify pixel channel order against the hardware before changing the constructor. Never erase the PIC to solve a host-side problem.

Body-connected experiments are outside this release. Do not connect electrodes to a USB-connected, mains-connected or motor-powered board. A battery alone does not establish patient safety; use a validated isolated acquisition device and keep actuators and measurement hardware separate. No medical use is claimed.

Source references and licensing are in SOURCES.md and LICENSE. The archive is an engineering preview: host tests passed; physical and embedded toolchain tests pending.
