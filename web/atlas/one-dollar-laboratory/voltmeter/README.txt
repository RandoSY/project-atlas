ATLAS V01 • USB Voltmeter • 0.1 bench preview • 28 December 2026
https://randosy.github.io/project-atlas/atlas/one-dollar-laboratory/voltmeter/

Use only the Seeed Studio XIAO CH32X035, stock TinyUF2, USB CDC, 16 KB layout.
The ATLAS Virtual DMM Rev 3 inspired the layout. This meter uses direct A0
and has no divider or input protection. It cannot measure current or resistance.
Use only the board's own GND to 3V3 range. Never attach mains, 5 V or an
external powered circuit. USB shares ground with the host.

Build
Arduino CLI 1.6.1, WCH ch32v 1.0.8-dev.4, Seeed Arduino support v1.1.
https://wiki.seeedstudio.com/xiao-ch32x035-getting-started/
Put Voltmeter.ino in a Voltmeter folder. With Seeed's board kit installed:
arduino-cli compile --fqbn WCH:ch32v:XIAO_CH32X035 --output-dir out Voltmeter
Run the installed board core's tools/uf2conv/uf2conv.py with Python 3:
python3 uf2conv.py -c -f 0x699B62EC -b 0x4000 -o Voltmeter.uf2 out/Voltmeter.ino.bin
Build result: 11,620 bytes program, 1,424 bytes static RAM. 47 UF2 blocks.
2c8e1528bb4328a68387305c9d8e3a5a43813bbb970eee774a39f18fba60c94e  Voltmeter.uf2

Bench procedure
1. Save the previous sketch. Hold R during USB connection and copy the UF2
   to XIAO035BOOT. Use the recovery guide in The One-Dollar Laboratory if needed.
2. Unplug before each wiring change. First connect A0 to GND, then in a
   separate trial A0 to 3V3. Never connect 3V3 directly to GND.
3. On desktop Chrome or Edge open the dashboard via HTTPS. Close Serial
   Monitor. Connect USB, select the board, and check for USB LIVE.
   Expect codes near 0 and 4095 respectively. LIMIT flags either endpoint.
4. Try the potentiometer circuit in Wiring. Compare with an independent meter.
   Record actual supply voltage, offset, noise and deviations before claiming
   accuracy. No calibration or physical board tests have been performed.
5. Hold pauses logging. Clear resets statistics. CSV is a rolling 6,000 rows
   with browser receipt timestamps. Min/max are since Clear or source change.
   Save before changing sources. After two seconds without valid data the
   reading clears. Disconnecting never silently switches to simulation.
6. Protocol: ASCII ATLAS1,<decimal 0..4095> CRLF, nominal 10 Hz, 115200.
   Browser tests used a synthetic serial stream including malformed data.
