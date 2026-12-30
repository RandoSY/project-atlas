// 01  A clock you can see. Only the XIAO and USB data cable are needed.
#include <Arduino.h>
uint32_t previous = 0;
unsigned long count = 0;

void setup() {
  Serial.begin(115200);
}

void loop() {
  uint32_t now = millis();
  if (now - previous < 1000) return;  // come back on the next pass
  previous = now;
  Serial.print("tick ");
  Serial.print(++count);
  Serial.print(" at ms ");
  Serial.println((unsigned long)now);
}
