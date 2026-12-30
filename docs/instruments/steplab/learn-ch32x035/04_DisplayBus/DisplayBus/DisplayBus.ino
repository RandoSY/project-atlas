// 04  The knob becomes an instrument. Watch both screens.
#include <Arduino.h>
#include <Wire.h>
#include <stdio.h>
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

bool screen;
void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  Wire.begin(); // SDA = D4, SCL = D5
  screen = startDisplay();
  if (screen) oled.drawString(0, 0, "StepLab 04");
}

void loop() {
  int code = knobCode(analogRead(potInput));
  char line[17]; // 16 columns plus the end marker
  snprintf(line, sizeof line, "Limit %3d mg", thresholdMg(code));
  Serial.print(line);
  Serial.println(screen ? " OLED OK" : " No OLED at 0x3C");
  if (screen) oled.drawString(0, 3, line);
  delay(150);
}
