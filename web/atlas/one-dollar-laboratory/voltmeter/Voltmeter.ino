// Project ATLAS | XIAO CH32X035 | USB CDC, 16 KB TinyUF2 layout
// A0 relative to board GND. Use only 0 to 3V3. No input protection.
// ASCII line protocol: ATLAS1,<12-bit ADC code> CR LF. Nominally 10 Hz.
void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}
void loop() {
  int sample = analogRead(A0);
  Serial.print("ATLAS1,");
  Serial.println(sample);
  delay(100);
}
