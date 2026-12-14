# API cross-reference

Include `<AtlasRekaBit.h>`; use `atlas::RekaBit`, `atlas::MicroBitV2`. The REKA:BIT class inherits `RekaProtocol`. `bool` returns indicate transaction or argument success, **not the state being read**. Read methods use output references. RGB methods returning `void` cannot verify physical output. Do not invoke Wire or RGB functions concurrently from BLE callbacks.

| MakeCode function | Arduino method | Notes |
|---|---|---|
| limit(value,min,max) | RekaProtocol::limit(v,lo,hi) | Integer clamp |
| i2cRead(register) | reka.i2cRead(reg,byte&) | Repeated-start, bool status |
| i2cWrite(register,data) | reka.i2cWrite(reg,byte) | Two-byte write; expert only |
| brakeMotor(motor) | reka.brakeMotor(channel) | M1, M2, All |
| runMotor(motor,direction,speed) | reka.runMotor(channel,dir,speed) | 0–255; break-before-make |
| disableServo(servo) | reka.disableServo(channel) | S1–S4, All |
| setServoPosition(servo,position) | reka.setServoPosition(channel,deg) | 0–180 degrees |
| clearAllRgbPixels() | reka.clearAllRgbPixels() | Both pixels off |
| setRgbBrightness(brightness) | reka.setRgbBrightness(n) | 0–255; default 25 |
| setAllRgbPixelsColor(color) | reka.setAllRgbPixelsColor(rgb) | 0xRRGGBB |
| setRgbPixelColor(pixel,color) | reka.setRgbPixelColor(i,rgb) | 0,1; bool |
| colors(color) | RekaProtocol::colors(RgbColors::Red) | Palette enum |
| rgb(red,green,blue) | RekaProtocol::rgb(r,g,b) | RGB packing |
| isPowerOn() | reka.isPowerOn(bool&) | Nonzero means on |
| isLowBatt() | reka.isLowBatt(bool&) | Nonzero means low |
| isOvervoltage() | reka.isOvervoltage(bool&) | Nonzero means overvoltage |
| readVin() | reka.readVin(float&) | Volts, raw /10 |
| extension startup | reka.begin() | Starts external Wire and RGB; stops motors, disables servos |
| background power-cycle reset | reka.servicePower(true) | Call often; optional reset, default false |

Additional: `firmwareRevision(uint8_t&)`, `stopAll()`, `lastError()`, `servoCode(int)`, constructor accepting `TwoWire&`. `servicePower()` returns true on detected recovery/rise, not on every successful poll. The example does not enable automatic MCU reset. A lost bus cannot guarantee actuator stop; physically remove power when needed.

## Register map (7-bit I2C address 0x08, external Wire)

| Hex | Name | Direction / meaning |
|---|---|---|
| 00 | Revision | Read raw revision byte |
| 01–04 | Servo1–4 | Write 0 disable, 50–250 position code |
| 05 | M1A | Write forward speed |
| 06 | M1B | Write reverse speed |
| 07 | M2A | Write forward speed |
| 08 | M2B | Write reverse speed |
| 09 | LowUpper | Named low-battery upper threshold; undocumented encoding/access |
| 0A | LowLower | Named low-battery lower threshold; undocumented encoding/access |
| 0B | OverThreshold | Named overvoltage threshold; undocumented encoding/access |
| 0C | Vin | Read 0.1 V per count |
| 0D | Power | Read nonzero = on |
| 0E | LowBattery | Read nonzero = low |
| 0F | OverVoltage | Read nonzero = overvoltage |

Do not write 09–0B or unknown registers without vendor documentation. Never assume the PIC's revision or read-back behavior for actuator registers. RGB pixels use P8 directly, not 0x08. The two 0x08 values describe different things (pin index and bus address).

## Native micro:bit V2

| Method | Meaning |
|---|---|
| begin() | Buttons, internal Wire1 |
| buttonA(), buttonB() | Active-low physical switch, true when pressed |
| analogEdge(pin) | P0, P1, P2 raw counts; -1 invalid pin |
| microphoneEnable(bool), microphoneRaw() | Enable onboard mic and read ADC |
| microphonePeakToPeak(windowMs) | Blocking raw amplitude, capped at 100 ms |
| displayBegin(), displayEnd() | Claim/release matrix pins |
| setPixel(x,y,on), setRows(uint8_t[5]), clearDisplay() | Frame buffer; x bit 0–4 |
| serviceDisplay() | Cooperative refresh, frequent loop calls |
| speakerTone(hz,ms), speakerOff(), serviceSpeaker() | Cooperative square wave, 20–2000 Hz requested; no guaranteed tone accuracy |
| touchGround(pin) | Digital resistive contact to GND only; NOT capacitive touch |
| beginMotion() | Probe/configure LSM303AGR at 0x19 and 0x1E |
| acceleration(XYZ&), magneticField(XYZ&) | Raw sensor-frame g and microtesla; no calibration/orientation transform |
| readInternal(addr,reg,dst,n), writeInternal(addr,reg,v) | Expert internal I2C access |

Arduino core provides standard GPIO, ADC, PWM, Wire, SPI and Serial. Not a full reimplementation of the MakeCode micro:bit runtime. Shared pins: display uses P3/P4/P6/P7/P10; buttons P5/P11; RGB P8; SPI P13/14/15; external I2C P19/P20. Internal indices 21–34 are variant specific. Do not write raw Nordic pin numbers to Arduino functions. Sensor board revisions may differ. Speaker needs the appropriate LF clock configuration to free its pin.
