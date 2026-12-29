ATLAS INSTRUMENT 06 | What Counts as a Step? | StepLab 0.2
Adjustable recording pedometer — XIAO CH32X035 only
Bench candidate, 29 December 2026. No radio, phone or PC needed during a walk.

BEFORE ASSEMBLY
No external EEPROM. This release reserves 0xD800 through 0xF7FF in the
XIAO code flash for eight rotating 1 KiB slots. Each 864-byte report is
saved on stop, read back and checked. Wait for SAVED before removing power.
Export before updating firmware. Updates may erase old walks. The UF2 is
linked at 0x4000 and ends before 0xD800. Do not use this layout on other
boards. A runtime image-size guard disables saving on overlap.
Use a regulated USB-C power bank that stays awake at low current. Test this
for longer than your walk. Switch off only after SAVED appears.

WIRE WITH POWER REMOVED
Common 3V3 and GND. Keep I2C short with pull-ups to 3V3 only. Check breakout
labels, pin order, regulator requirements and existing pull-ups. Use a single
effective pull-up pair (around 4.7 kOhm per line for a short bus).
 D4 SDA and D5 SCL connect in parallel to both I2C devices
  * GY-291 ADXL345, CS high, SDO low (0x53) or high (0x1D).
    Use a module rated for 3.3 V input and logic.
  * 0.96 inch SSD1306 128x64 four-pin I2C OLED at 0x3C.
 Add a 100 nF ceramic capacitor across 3V3 and GND on the carrier.
 XIAO A0 to 10 kOhm linear pot wiper. Outer terminals GND and 3V3.
 Swap the ends if clockwise lowers sensitivity.
 D2 to momentary normally open button to GND. Internal pull-up enabled.
 D3 through 1 kOhm to NPN base (e.g. 2N3904). Emitter to GND,
 collector to negative of low-current 3.3 V active piezo, positive to 3V3.
 Check transistor pinout. Isolate the buzzer mechanically from the sensor.
 Do not feed 5 V to signal pins.

INSTALL
On the Seeed Studio XIAO CH32X035 with factory UF2 loader, hold R while
connecting a USB data cable. Copy StepLab.uf2 to XIAO035BOOT. Wait for reboot.
Do not use this binary with a WeAct board or a different bootloader layout.
Source build: extract the ZIP and open StepLab/StepLab.ino in Arduino IDE.
Use WCH CH32 MCU EVT Boards 1.0.8-dev.4 with Seeed Arduino support kit v1.1,
16K bootloader at 0x4000, USB CDC Serial, UF2, and U8g2 2.36.19.
See https://wiki.seeedstudio.com/xiao-ch32x035-getting-started/
Set DISPLAY_ON or SAVE_FLASH to 0 and recompile to omit those features.

CAPTURE
1. Expect CALIBRATE on a new unit. SENSOR ERROR requires checking power,
   address and wiring before restarting.
   Knob shows live mg. Final is the previous walk's ending threshold.
2. Clip firmly at the waist. In idle, start with low sensitivity (400 mg).
   Adjust between short trials until one brief chirp follows each footfall.
   A higher ADC lowers the threshold down to 20 mg. Keep the knob fixed
   within each trial. A partner can help adjust and independently count.
3. Tap to begin. A double tap during recording marks a boundary (up to 15).
   A single tap stops after a 350 ms double-tap window. Hold while recording
   to stop directly. Wait for SAVED. RAM ONLY indicates a failed or omitted
   write. Do not remove power if you need that report.
4. Alternatively hold from idle for 1.2 s. A five-second preparation period
   precedes a start tone and a 360-second recording. This measures motion,
   not distance. Idle chirps resume after stop. Session IDs are local to
   the unit. There is no real-time clock. Label each exported file by device.
5. Reconnect to a computer. Open the ATLAS dashboard in desktop Chrome/Edge,
   close Serial Monitor, Connect USB and select the CDC port. Latest walk
   loads automatically. Read memory retrieves up to eight completed walks,
   oldest overwritten first. Select Walk records and export CSV before
   switching units. Add trial saves your labels to this tab for CSV export.

ANALYZE
50 Hz, full resolution +/-4 g, approximately 3.906 mg per count.
Subtract a slow baseline from vector magnitude. Detect positive peaks when
the signal falls below half threshold. Reject accepted events spaced under
300 ms. Weak counts subthreshold excursions of at least 10 mg. These are
not necessarily steps. Mean cadence uses all elapsed time including pauses.
The summary stores initial ADC, ending ADC and threshold, timing, peak and
rejection statistics, errors and missed sample periods. Each interval stores
its own ending setting. No raw waveform is retained after standalone walks.
For detailed diagnostics use live USB before a bench trial.
Serial 115200, uppercase, newline terminated
 STATUS CAL START STOP MARK 6MIN REPORT HISTORY STREAM ON STREAM OFF
 BEEP ON BEEP OFF HELP
 S,uptime_ms,x_counts,y_counts,z_counts,motion_mg,adc,limit_mg,hit,steps,elapsed_ms,recording
 REPORT or LAP or MARK,id,interval,ms,steps,adc,limit_mg,mean_mg,max_mg,weak,too_soon,errors,gaps
 RANGE,min_threshold_mg,max_threshold_mg
 SWEEP,39 counts from 20 to 400 mg in 10 mg steps
 INITIAL,adc
Dashboard keeps approximately the latest 60,000 lines in memory until reload
or reconnection. Download serial log before leaving. No cloud upload.

BENCH ACCEPTANCE BEFORE USING RESULTS
* Compare knob extremes and resting axes. Expect about 1 g total at rest.
* Check 60 seconds stationary, then lightly disturb the case once. Listen
  for self-triggering. Repeat with BEEP OFF. Inspect errors and gaps.
* Record 20 counted steps, mark, then 20 more. Compare interval sums,
  observed footfalls and false chirps separately. Repeat at three settings.
* Photograph final ADC via REPORT or note OLED threshold. Remove power after
  SAVED, reconnect and compare REPORT and HISTORY with the same session.
* Repeat with another walker, same attachment, then swap GY-291 modules.
  Report a range of usable settings and test it again on a fresh walk.

SOFTWARE CHECKS
Arduino CLI cross-build for XIAO, UF2 payload comparison, synthetic 100-step
test and two laps, mock flash rollover and damaged-record rejection,
Chromium simulated USB, CSV and small viewport. Physical tests pending.
Run python test.py from the extracted package root with Playwright
and Chromium installed (set CHROMIUM to its path). Run the C++ checks with
g++ -std=c++11 -x c++ StepLab/test.cpp.txt -o check && ./check
g++ -std=c++11 -Imock mock/test.cpp -o check && ./check


EXPERIMENT   |   What changes a detector's sensitivity?
The knob sets the chirp threshold. Independently, 39 silent counters see
the very same samples. Each has its own peak, reset and 300 ms timing state.
The sweep covers the full walk. ADC start, end and threshold range show
whether the knob changed. No waveform reconstruction is implied.
1. Use anonymous walker codes. Try one walker and one pace, changing only
   placement (e.g. waist, close pocket, loose pocket). Record orientation.
2. At one placement compare usual and shorter steps. Keep surface fixed.
3. Compare walkers using the same device and placement. Repeat each condition
   three times in varied order. Stop between conditions. Export every eight
   trials. Label each under Walk records, then Add trial and Download CSV.
4. Compare matched thresholds with a new counted walk. Compare the range
   across repeats. No exact count may occur. Count agreement can hide errors.
   Discard trials with sensor errors and investigate sampling gaps.
5. If using multiple modules repeat a condition on each with the same wearer.
