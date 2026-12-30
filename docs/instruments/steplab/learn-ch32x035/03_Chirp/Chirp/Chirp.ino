// 03  Two clocks: once per second, and 40 ms after each start.
#include <Arduino.h>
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

uint32_t lastBeat = 0;

void setup() {
  pinMode(D3, OUTPUT);
  digitalWrite(D3, LOW);
  Serial.begin(115200);
}

void loop() {
  uint32_t now = millis();
  serviceBuzzer(now);
  if (now - lastBeat >= 1000) {
    lastBeat = now;
    chirp(now);
    Serial.println("chirp");
  }
}
