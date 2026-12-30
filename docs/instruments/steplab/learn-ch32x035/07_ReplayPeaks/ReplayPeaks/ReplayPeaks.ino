// 07  A repeatable walk on the bench. No sensor or buzzer required.
#include <Arduino.h>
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

const int limit = 80; // change to 60, then 130
const int traceMg[] = {0, 20, 55, 110, 90, 41, 40, 0, 0, 120, 0, 0, 65, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 80, 55, 40, 0};

void setup() { Serial.begin(115200); }
void loop() {
  peak = 0;
  seen = false;
  int steps = 0;
  Serial.println("ms,motion_mg,held_peak_mg,result,steps");
  for (unsigned i = 0; i < sizeof(traceMg)/sizeof(traceMg[0]); i++) {
    uint32_t when = i * 20UL; // simulated clock
    int held = traceMg[i] > peak ? traceMg[i] : peak;
    int result = decide(when, traceMg[i], limit);
    if (result == accepted) ++steps;
    Serial.print((unsigned long)when); Serial.print(',');
    Serial.print(traceMg[i]); Serial.print(',');
    Serial.print(held); Serial.print(',');
    Serial.print(result == accepted ? "STEP" : result == weak ? "WEAK" :
                 result == tooSoon ? "EARLY" : "-");
    Serial.print(','); Serial.println(steps);
  }
  delay(4000); // time to read the table before the identical replay
}
