PROJECT ATLAS   /   THE ONE-DOLLAR LABORATORY
WeAct CH32X035F8U6   •   TinyUF2 + USB voltmeter   •   v0.1 bench candidate

Start with Voltmeter.html in desktop Edge or Chrome. Simulation works with no board.
The original ATLAS LCD, chart, hold, min/max and CSV capture are included.

USB INSTALLATION ON WINDOWS 11

1. Use a spare WeAct CH32X035F8U6 Core Board. Check the marking and compare
   with WeAct-schematic.pdf (V1.0). Disconnect all other WCH devices and
   external wiring. Flashing replaces the existing program. Save your source
   and any data you need first. This release has not been tried on hardware.

2. Obtain the Windows wchisp.exe utility from https://github.com/ch32-rs/wchisp/releases
   or extract just tool/wchisp.exe from Seeed's XIAO CH32X035 recovery kit
   https://files.seeedstudio.com/wiki/XIAO-CH32X035/downloads/getting-started/xiao-ch32x035-bootloader-recovery.zip
   Put wchisp.exe next to loader.bin. Do not run Seeed's flash scripts.
   Their target is the G8U6. Extract the ATLAS ZIP before proceeding.

3. With power disconnected hold KEY (K1, USB D+), plug a USB data cable
   into the PC, then release KEY. This selects WCH factory ISP. No drive
   is expected yet. If Windows cannot access it, use https://zadig.akeo.ie/
   Options > List All Devices. Only for USB Module 1A86:55E0 select WinUSB.
   Stop if the identity differs. Leave serial and disk drivers alone.

4. Open PowerShell in this folder. Run the following first.

   .\wchisp.exe info

   Check for CH32X035F8U6 and read protection disabled (RDPR 0xA5).
   Stop on a mismatch, ambiguous result or protection. Do not change option
   bytes or use unprotect. If ISP exits, repeat step 3 before flashing.

   .\wchisp.exe flash .\loader.bin

   Require Verify OK. Unplug. This is the only file to flash with ISP.
   If it fails, save the console output and repeat detection before retrying.

5. Temporarily connect PA1 to GND, plug USB in, then remove the jumper
   when ATLAS035 appears. Look for INFO_UF2.TXT and ATLAS-WeAct-X035F8-24K.
   Copy ATLAS-Voltmeter.uf2 onto that drive. Allow the board to finish
   and reconnect as a serial device. If needed after the copy finishes,
   unplug and reconnect with PA1 free. A blank or invalid application
   should stay in the loader automatically. Do not format the drive.

6. For subsequent ATLAS uploads repeat step 5. KEY selects factory ISP,
   PA1 low at power-up selects our loader. A failed or partial upload
   requires reconnecting and copying the whole file again. If the drive
   never appears, try step 3 and confirm factory ISP still responds.
   A WCH-LinkE is a fallback for debugging. No automatic rollback.

FIRST MEASUREMENTS

Disconnect power before wiring. Start with PA0 tied to GND. With USB power
restored, close any serial monitor. Open Voltmeter.html, Controls > Connect
USB and choose WeAct USB Voltmeter. Confirm USB LIVE, near zero counts and
about ten samples per second. If Web Serial is blocked on a local file,
run py -m http.server 8080 --bind 127.0.0.1 in this folder and visit
http://127.0.0.1:8080/Voltmeter.html in Edge or Chrome.

With USB unplugged remove the ground jumper from PA0. Wire the outer ends
of a 10 kOhm linear pot to regulated 3V3 and GND, center wiper to PA0.
Leave PA1 open. Never use VCC, VBUS, 5 V, negative or unknown voltages,
external powered circuits or mains. PA0 has no added input protection.
If uncertain about the 3V3 pin, stop after the ground test.

Sweep slowly. Look for a monotonic response, roughly 2048 at midpoint and
near 4095 at the top. Compare against a trusted meter, save CSV and check
power cycling. Nominal scale is count x 3.300 / 4096, uncalibrated.
For faults record board revision, wchisp output (remove UID), drive name,
Windows COM port and a few serial lines. Serial format is ASCII at 115200,
e.g. ATLAS1,2048 followed by CR LF. Actual transport uses USB CDC.
