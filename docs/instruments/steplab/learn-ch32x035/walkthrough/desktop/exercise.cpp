// This file includes the sketch selected by the include path in run.sh.
#include "StepLab.ino"

void send(const char *command) {
  Serial.input = std::string(command) + "\n";
  loop();
}

void advance(int milliseconds) {
  for (int i = 0; i < milliseconds; ++i) {
    ++t;
    loop();
  }
}

int main() {
  setup();
  send("STATUS");
  send("START");
  // Two single-sample excursions, one in each lap.
  for (t = 1; t <= 3000; ++t) {
    z = (t == 500 || t == 2000) ? 340 : 256;
    if (t == 1500) send("MARK");
    else loop();
  }
  send("STOP");
  assert(durable && last.used == 2 && last.total.steps == 2);
  assert(last.laps[0].steps == 1 && last.laps[1].steps == 1);
  assert(last.total.mg == (buttonPin == D7 ? 80u : 192u));

  // Simulate the startup scan with only the cached result cleared.
  last = Report{};
  durable = false;
  setup();
  send("REPORT");
  assert(last.id == 1 && durable && last.total.steps == 2);

  // A stationary timed session should stop without user input.
  send("6MIN");
  assert(walk.waiting);
  advance(5000);
  assert(!walk.waiting && walk.active);
  advance(360000);
  assert(!walk.active && last.total.gaps == 0 && last.total.steps == 0);
  assert(last.total.ms == 360000 && last.id == 2);
}
