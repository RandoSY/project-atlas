# Hardware acceptance checklist (all physical tests pending)

Record board revision, PIC revision, n-able platform/core version, dependency versions, date and observations. Test with no electrodes, motors, servos or other external loads initially.

| Stage | Test | Acceptance |
|---|---|---|
| 1 | `pio run -e native_only` | ARM build success |
| 2 | Upload native_only via documented method | micro:bit center pixel; USB monitor HELP |
| 3 | `STATUS`, buttons, PIX | Counts change, coordinate orientation confirmed |
| 4 | NativeFeatures example | Motion ID detected or explicitly unsupported; mic response to sound |
| 5 | Build/upload serial_only on unpowered actuator board | No unexpected movement, status identifies PIC |
| 6 | Safe board supply, no loads | PIC revision stable; voltage matches meter within resolution/tolerance; state flags sensible |
| 7 | RGB 255 0 0 / 0 255 0 / 0 0 255 | Correct colors and brightness; verify channel order |
| 8 | One unloaded servo, safe fixture | Hold A, SERVO 1 90; release A disables signal; safe mechanical travel |
| 9 | One motor, wheels off floor | Hold A, MOTOR 1 40, reverse -40, release A; STOP; timeout after 1.5 s |
| 10 | Repeat channels and all | M2, S2–S4; direction verified; no bus errors |
| 11 | Power cycle and induced bus loss with actuators removed | Detect changes; no unintended restart; understand stop cannot work on disconnected bus |
| 12 | Build/upload gateway | Android BLE terminal discovers ATLAS-REKA and subscribes to NUS TX |
| 13 | BLE STATUS, RGB, PIX | Responses and visual changes; actuator commands rejected; BLE STOP accepted |
| 14 | Long run | Monitor serial/ BLE, reset, LED flicker and errors; record regressions |

Do not mark hardware acceptance as passed until performed. Restore standard micro:bit software by loading a known-good micro:bit V2 HEX from MakeCode; this does not rewrite the PIC. Never erase or attempt to program the PIC without the original recovery firmware. Use physical power disconnect for faults.
