# Executive summary | ATLAS RT0 for micro:bit V2
**December 16, 2026 • Engineering source release 0.3.0 • DIY Motor:bit first**

## Decision and purpose
Start with the equipment already on the bench. The educational objective is to follow a command from the Root Web IDE through a BLE packet to a motor voltage, then compare the predicted motion with the physical result. The first exercise requires no purchased sensors. A pair of ordinary geared motors allows a timed trial. The same code has an optional quadrature input path for later tests.

The acceptance exercise is a loop created in the SAM Root IDE. Four 100 mm forward moves alternate with four clockwise 90 degree turns. Starting at (0,0) and 90 degrees, the expected corners in millimetres are (0,100), (100,100), (100,0) and (0,0). The last turn restores the starting heading. Each command must finish and return the original request ID before the host advances. Firmware contains general motion commands. The only scripted square lives on the test computer.

## What was recovered and ported
The earlier ATLAS RT0 ESP32-C3 0.1.0 package and desktop SDK 0.2.0 were recovered. The original physical evidence was a successful Level 1 LED exercise on the C3. It established a useful connection baseline. This release carries forward the advertised ATLAS-RT0 name, Root discovery service, manufacturer field, scan-response state, Device Information service, Nordic UART RX and TX, 20-byte frames, big-endian fields and CRC-8 polynomial 0x07. Firmware 2.7 and protocol 1.3 are compatibility values. The ATLAS software version is 0.3.0. The serial is a fixed bench identifier and must be made unique for multiple robots.

## Single-processor organization
The nRF52833 owns the application. The Motor:bit TB6612 supplies motor current. Zephyr handles Bluetooth and schedules the application. BLE writes enter a 32-frame queue with a session tag. A control pass takes a sensor snapshot, updates the model and PWM, and accepts up to eight requests. A separate sender handles the 64-frame reply queue, notifications and indications. A sensor worker reads the internal motion sensors and optional external I2C devices. GPIO callbacks capture ultrasonic pulse edges and encoder counts. These rates are design targets. The loop sleeps 10 ms per pass and the sensor worker sleeps 20 ms between passes. Neither period is a measured deadline.

## Motion, measurement and limits
The open-loop model integrates requested wheel velocity over elapsed time. Track width determines how much opposite wheel travel produces a turn. The default 120 mm track and duty scaling are placeholders. Real motion varies with friction, startup torque, voltage and wheel slip. Physical heading correction is opt-in. It compares horizontal magnetic vectors before and after a quarter turn on an upright board. It tests sample validity, field magnitude and acceleration near 1 g, then can issue one correction for a moderate angle error. A near-1 g reading alone cannot prove rest. There is no gyro or direct distance measurement in the base configuration. The accelerometer also supplies the protocol acceleration response. It is not double-integrated for distance.

Encoder mode counts rising A edges, samples B for direction and uses separate speed control loops. Counts per wheel revolution, signs, low-speed quantization and control gains need verification. The ultrasonic extension requests a forward stop below 100 mm when a valid echo is available. Missing echoes do not guarantee clearance. No edge detection is provided. Use an open floor and an accessible physical power switch.

## Compatibility assessment
| Area | Present in source | Remaining evidence or gap |
|---|---|---|
| BLE and identity | Advertising, discovery, GATT, event masks, name, version, SKU, disconnect | Nordic build, over-air discovery and all three IDE levels |
| Drive | Individual and paired speeds, distance, turn, arc, pose and reset | Physical calibration, curved paths, interruption timing and encoder tuning |
| Outputs | One LED pixel, RGB values logged, buzzer tones, approximate sweeps and phrase chirp, optional pen PWM | Four independent RGB lights, exact sound synthesis and marker mechanics |
| Sensing | Acceleration, magnetic turn check, optional bumpers, touch, two light sensors, sonar and battery | Sensor mounting, chip variants, microphone behavior, thresholds and event timing |
| Controls | Local B stop, A arm, disconnect handling, queue fault handling and five-second continuous-speed timeout | Verify actual stop latency, power loss and reconnection. Timeout and arming differ from stock behavior |

The bench profile supplies synthetic battery and default light readings. Pen timing can be simulated with no servo. Missing live sensors can cause unanswered reads. Gravity settings are stored without physical compensation. The program does not implement a vendor updater, RT1 color scanning, climbing or erasing. Complete RT0 equivalence remains unproven.

## Evidence and next decision
The archived C++ engine and the new portable C engine ran the same eight steps. All eight command numbers, request IDs, X/Y coordinates and headings matched. The C harness also checks identity, CRC rejection, arming, stop, range inhibition, disconnect state and synthetic heading vectors. The comparison omits timestamps, BLE radio behavior and actual movement. TEST_RESULTS.txt contains the trace. The target SDK, connected micro:bit, browser and physical chassis were unavailable here. No HEX, target memory report or hardware pass is claimed.

First qualify the new target using the original LED exercise. Then run the square with outputs disabled. Finally measure five floor trials before and after calibration. Record endpoint separation, heading error and side lengths. A suggested initial engineering goal is at most 20 mm closure error and 10 degrees final heading error on four of five trials. This is a proposed criterion, not a measured result or vendor specification. Use the observed spread to decide whether optical encoders are worth adding. Keep other chassis as separate board drivers after the DIY baseline works.
