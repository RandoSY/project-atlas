// 02  Measure voltage first. Then give the reading physical meaning.
#include <Arduino.h>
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

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  int raw = analogRead(potInput);
  int code = knobCode(raw);
  Serial.print("raw:"); Serial.print(raw);
  Serial.print(",code:"); Serial.print(code);
  Serial.print(",limit_mg:"); Serial.println(thresholdMg(code));
  delay(200); // OK here. This sketch has no other job.
}
