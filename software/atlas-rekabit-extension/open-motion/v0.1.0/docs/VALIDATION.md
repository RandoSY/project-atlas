# Validation and board bring-up

## Evidence levels

1. Public host code: register numbers, I2C address and one-byte transactions, motor encodings, servo position code, power status and VIN scaling. No hidden firmware or schematic.
2. Desktop: core logic assertions with compiler warnings and UBSan. Does not validate target peripherals, pinout, clock or RAM/flash fit.
3. Isolated PIC bench: compile XC8 for PIC16F1827; inspect map and configuration bits; verify I2C ACK, repeated START, multibyte transfer, bus recovery and injected encoder edges. No motors or servo connections; synthetic 5.0 V telemetry is deliberate. A hardware watchdog is not enabled in this profile.
4. Original board observation (factory firmware intact): photograph both faces and document revision; with power removed and capacitors discharged trace I2C, power sense, drive outputs, servo outputs, ICSP and potential spare pins. With safe current-limited supply and no load, observe logic signals using a scope. Never inject programming voltage into unverified pads. Obtain Cytron's permission/documentation and recovery image before any erase. Confirm motor driver input polarity and brake/coast truth table, switching frequency, timing and interlocks. Characterize voltage divider, thresholds, fault behavior and power cycling under safe supply limits. Never exceed board ratings.
5. Design board HAL: implement motor PWM/bridge safe transition, servo scheduler, calibrated ADC with independent power protection, hardware watchdog, and encoder mapping. Test each independently on a bench load. If GPIO insufficient, add an external encoder peripheral; do not sacrifice existing power safety.
6. Integrate: verify all legacy transactions and extension register operations; characterize interrupt latency and lost encoder edges with signal generator; inspect XC8 flash and RAM usage, stack depth and worst-case execution. Add measured fail-safe behavior and test emergency stop/power cut.
7. Chassis: wheels off ground, establish polarity, count direction, counts per wheel rev, motor current, commanded target limits, PI tuning, low-speed stall policy. Ground tests only after bench signoff. ROOT RT0 distance/turn needs calibrated odometry and IDE command verification.

## Acceptance record (not yet performed on target)

Record hardware revision, compiler and device pack versions, config bits, map file, current limit, firmware SHA256, logic traces, pass/fail and reviewer. Validate every test at the maximum expected encoder edge rate and under concurrent I2C/servo traffic. The desktop test output is in HOST_TEST_RESULT.txt.
