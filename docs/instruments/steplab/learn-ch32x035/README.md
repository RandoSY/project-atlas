# StepLab programming course | XIAO CH32X035

Learn how a sample becomes a step. Ten numbered programs, two wiring paths, one detector.

[Complete course ZIP](StepLab-CH32X035-Ten-Programs.zip) · [30-page programmer's guide](StepLab-CH32X035-Programmers-Guide.pdf)

1. Export stored walks first. Extract the entire ZIP.
2. Open the PDF. Read pages 3, 4 and 25 before connecting the carrier.
3. Open Replay.html in a browser with no hardware. Follow pages 12, 13 and 26.
4. In Arduino IDE open 01_SerialClock/SerialClock/SerialClock.ino. Verify and upload. Use Serial Monitor at 115200.
5. Continue in order. Each numbered folder is independent. Use a copy for edits.

## Choose the carrier

| Hardware | Pot | Switch | Programs 02, 04, 08, 09 | Program 10 |
|---|---|---|---|---|
| B2-R1 or B-XIAO | D1 | D7 | Leave #define RUN1 0 | 10_StepLab/StepLab/StepLab.ino (0.3) |
| Original A or B-AG Run 1 | A0 | D2 | Set #define RUN1 1 in each | 10_StepLab/Run1/StepLab/StepLab.ino (0.2) |

Shared signals are D3 to the buzzer driver, D4 SDA and D5 SCL. The teaching sketches expect sensor address 0x53 and the OLED at 0x3C. Use a verified 3.3 V module. Confirm pin order and the actual module voltages before attachment. Use the matching board's assembly guide. Keep the .h files beside the final sketch. The ESP header in 0.3 is inactive for the CH32X035.

## Reading plan

| Program | Sketch | PDF | Question |
|---|---|---|---|
| 1 | [SerialClock](01_SerialClock/SerialClock/SerialClock.ino) | 5 | Can a program tell time? |
| 2 | [ReadKnob](02_ReadKnob/ReadKnob/ReadKnob.ino) | 6 | Which way is more sensitive? |
| 3 | [Chirp](03_Chirp/Chirp/Chirp.ino) | 7 | Can a beep run in the background? |
| 4 | [DisplayBus](04_DisplayBus/DisplayBus/DisplayBus.ino) | 8 | Can the knob explain itself? |
| 5 | [ReadAxes](05_ReadAxes/ReadAxes/ReadAxes.ino) | 9 | Which way is down? |
| 6 | [FindMotion](06_FindMotion/FindMotion/FindMotion.ino) | 11 | Can we remove the steady part? |
| 7 | [ReplayPeaks](07_ReplayPeaks/ReplayPeaks/ReplayPeaks.ino) | 12 | What deserves a count? |
| 8 | [HearSteps](08_HearSteps/HearSteps/HearSteps.ino) | 14 | Can you tune by ear? |
| 9 | [PocketCounter](09_PocketCounter/PocketCounter/PocketCounter.ino) | 15 | Can it remember one walk? |
| 10 | [StepLab](10_StepLab/StepLab/StepLab.ino) | 16 | Read the real instrument |

Pages 17-19 trace the full firmware. Pages 20-22 compare sources and explain C++ syntax. Pages 23-25 include a field sheet, troubleshooting and board selection. Pages 26-30 explore the desktop test, timing, adaptation and cadence.

## Test status

Programs 01-09 are teaching source. They have not been compiled on the target or run on a physical board during course production. Use Verify for each sketch. The offline replay logic was exercised across 20-400 mg with both synthetic signals. The course PDF was generated and structurally checked without a visual render. The supplied firmware examples are preserved from the project sources. Program 10 is one lesson with two alternative existing hardware editions. These files do not change the active board release.

Run the optional desktop test from 10_StepLab/HostTest using g++ -std=c++11 -x c++ test.cpp.txt -o walktest and then run the resulting program. No Arduino libraries are needed for this test.

## Source trail

- [StepLab repository snapshot](https://github.com/RandoSY/project-atlas/tree/cc70e7f118498d4bcbb8f304d9ca8374d367987b/web/atlas/instruments/pedometer) with 0.2 in StepLab and 0.3 in rev-b/StepLab.
- [Board versions](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/versions/) and [B2-R1 qualification](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/rev-b2/#bench-test).
- [Seeed installation guide](https://wiki.seeedstudio.com/xiao-ch32x035-getting-started/) and [Analog Devices ADXL345 Rev. G](https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf).
- Neil Zhao, [Full-Featured Pedometer Design Realized with 3-Axis Digital Accelerometer](https://www.analog.com/en/resources/analog-dialogue/articles/pedometer-design-3-axis-digital-acceler.html), Analog Dialogue, 2010.
- GetFit, Accelerometer Tutorial (ADXL-345), pp. 6-8. The guide adapts the tilt experiment for Arduino. Prior gait investigations inform the comparison labs. These are design exercises, not validation results.
