// 09  A one-button walk in RAM. A second press stops it.
#include <Arduino.h>
#include <stdio.h>
#include <Wire.h>
// Check that the device is actually an ADXL345. B2-R1 grounds SDO.
const byte address345 = 0x53;

bool readRegisters(byte reg, byte *out, byte n) {
  Wire.beginTransmission(address345);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(address345, n) != n) return false;
  for (byte i = 0; i < n; ++i) out[i] = Wire.read();
  return true;
}

bool writeRegister(byte reg, byte value) {
  Wire.beginTransmission(address345);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

bool startSensor() {
  byte id;
  return readRegisters(0x00, &id, 1) && id == 0xE5
      && writeRegister(0x2D, 0x00) // standby while configuring
      && writeRegister(0x31, 0x09) // full resolution, +/-4 g
      && writeRegister(0x2C, 0x09) // 50 updates per second
      && writeRegister(0x2D, 0x08); // measure
}

int signedAxis(const byte *p) {
  return (int16_t)(p[0] | (uint16_t(p[1]) << 8));
}

bool readAxes(int &x, int &y, int &z) {
  byte data[6];
  if (!readRegisters(0x32, data, 6)) return false;
  x = signedAxis(data);
  y = signedAxis(data + 2);
  z = signedAxis(data + 4);
  return true;
}

#include <U8x8lib.h>
U8X8_SSD1306_128X64_NONAME_HW_I2C oled(U8X8_PIN_NONE);

bool startDisplay() {
  Wire.beginTransmission(0x3C);
  if (Wire.endTransmission() != 0) return false;
  oled.begin();
  oled.setFont(u8x8_font_chroma48medium8_r);
  oled.clearDisplay();
  return true;
}

void requireSensor() {
  if (startSensor()) return;
  for (;;) {
    Serial.println("Check ADXL345 at 0x53, power and wiring. Then reset.");
    delay(1000);
  }
}

// Select the carrier before Verify. Leave 0 for B2-R1, use 1 for Run 1.
#define RUN1 0
#if RUN1
const int potInput = A0;
const int keyInput = D2;
const int lowCode = 0;
const int highCode = 4095;
#else
// B2-R1 divider: 3V3 -- 6.2k -- 10k pot -- 1k -- GND. Wiper to D1.
const int potInput = D1;
const int keyInput = D7;
const int lowCode = 238;
const int highCode = 2619;
#endif
int knobCode(int raw) {
  if (raw <= lowCode) return 0;
  if (raw >= highCode) return 4095;
  return (int)(((raw - lowCode) * 4095L + (highCode - lowCode)/2)
               / (highCode - lowCode));
}

int thresholdMg(int code) {
  return 400 - (code * 380L + 2047) / 4095;
}

#include <math.h>
int baseline64 = 0;
int magnitudeMg(int x, int y, int z) {
  float sum = float(x)*x + float(y)*y + float(z)*z;
  return int(sqrtf(sum) * 3.90625f + 0.5f);
}

int motionMg(int magnitude) {
  if (!baseline64) baseline64 = magnitude * 64;
  baseline64 += magnitude - baseline64 / 64;
  return magnitude - baseline64 / 64;
}

uint32_t tick = 0;
bool sampleDue(uint32_t now) {
  uint32_t elapsed = now - tick;
  if (elapsed < 20) return false;
  tick += (elapsed / 20) * 20; // skip missed slots; never invent samples
  return true;
}

// One event per completed positive excursion.
// The time comparison is between decision times, not the maxima.
int peak = 0;
uint32_t lastStep = 0;
bool seen = false;
const int noise = 0, accepted = 1, weak = 2, tooSoon = 3;

int decide(uint32_t now, int motion, int limit) {
  if (motion > peak) peak = motion;
  if (peak < 10 || motion > limit/2 || motion >= peak) return noise;
  int candidate = peak;
  peak = 0;
  if (candidate < limit) return weak;
  if (seen && now - lastStep < 300) return tooSoon;
  lastStep = now;
  seen = true;
  return accepted;
}

bool sounding = false;
uint32_t chirpStarted = 0;

void chirp(uint32_t now) {
  digitalWrite(D3, HIGH); // through R1 and Q1 on the carrier
  chirpStarted = now;
  sounding = true;
}

void serviceBuzzer(uint32_t now) {
  if (sounding && now - chirpStarted >= 40) {
    digitalWrite(D3, LOW);
    sounding = false;
  }
}

unsigned long steps = 0;
int knob = 0, limitMg = 0;
bool recording = false;
bool lastRaw = false, pressed = false;
uint32_t changedAt = 0, startedAt = 0, duration = 0;
int finalMg = 0;
bool screen = false, sensorOK = true;
uint32_t lastDraw = 0;

void checkButton(uint32_t now) {
  bool raw = digitalRead(keyInput) == LOW;
  if (raw != lastRaw) { changedAt = now; lastRaw = raw; }
  if (now - changedAt < 25 || pressed == raw) return;
  pressed = raw;
  if (!pressed) return; // ignore release
  peak = 0;
  seen = false;
  if (!recording) {
    steps = 0;
    startedAt = now;
    recording = true;
    Serial.println("START");
  } else {
    recording = false;
    duration = now - startedAt;
    finalMg = limitMg;
    Serial.print("STOP,ms,steps,final_mg,");
    Serial.print((unsigned long)duration); Serial.print(',');
    Serial.print(steps); Serial.print(','); Serial.println(finalMg);
  }
}

void drawRow(uint32_t now) {
  if (!screen || now - lastDraw < 100) return;
  lastDraw = now;
  static int row = 0;
  char buf[17];
  unsigned long seconds = (recording ? now - startedAt : duration) / 1000;
  switch (row) {
    case 0: snprintf(buf, sizeof buf, "%-16s",
        !sensorOK ? "READ ERROR" : recording ? "RECORDING" : "READY / RAM"); break;
    case 1: snprintf(buf, sizeof buf, "Steps %9lu ", steps); break;
    case 2: snprintf(buf, sizeof buf, "Limit %3d mg    ", limitMg); break;
    case 3: snprintf(buf, sizeof buf, "Time %7lu s  ", seconds); break;
    default: snprintf(buf, sizeof buf, "Final %3d mg    ", finalMg);
  }
  oled.drawString(0, row, buf);
  row = (row + 1) % 5;
}

void setup() {
  Serial.begin(115200);
  pinMode(D3, OUTPUT);
  digitalWrite(D3, LOW);
  pinMode(keyInput, INPUT_PULLUP);
  analogReadResolution(12);
  knob = knobCode(analogRead(potInput));
  limitMg = thresholdMg(knob);
  Wire.begin();
  screen = startDisplay();
  requireSensor();
  tick = millis();
}

void loop() {
  uint32_t now = millis();
  serviceBuzzer(now);
  checkButton(now);
  drawRow(now);
  if (!sampleDue(now)) return;

  int x, y, z;
  if (!readAxes(x, y, z)) {
    peak = 0;
    sensorOK = false;
    Serial.println("READ ERROR");
    return;
  }
  sensorOK = true;
  knob = (3 * knob + knobCode(analogRead(potInput)) + 2) / 4;
  limitMg = thresholdMg(knob);
  int motion = motionMg(magnitudeMg(x, y, z));
  int result = decide(now, motion, limitMg);
  if (result == accepted) {
    if (recording) ++steps;
    chirp(now);
  }
  if (result == accepted) {
    Serial.print(recording ? "STEP," : "TUNE,");
    Serial.print(steps); Serial.print(','); Serial.println(limitMg);
  }
}
