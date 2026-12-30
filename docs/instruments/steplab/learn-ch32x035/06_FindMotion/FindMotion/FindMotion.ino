// 06  Separate slow gravity from faster changes.
#include <Arduino.h>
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

void requireSensor() {
  if (startSensor()) return;
  for (;;) {
    Serial.println("Check ADXL345 at 0x53, power and wiring. Then reset.");
    delay(1000);
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  requireSensor();
}

void loop() {
  if (!sampleDue(millis())) return;
  int x, y, z;
  if (!readAxes(x, y, z)) {
    Serial.println("READ ERROR");
    return;
  }
  int magnitude = magnitudeMg(x, y, z);
  int motion = motionMg(magnitude);
  Serial.print("magnitude:"); Serial.print(magnitude);
  Serial.print(",baseline:"); Serial.print(baseline64/64);
  Serial.print(",motion:"); Serial.println(motion);
}
