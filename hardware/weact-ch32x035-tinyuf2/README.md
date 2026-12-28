# ATLAS TinyUF2 and LCD voltmeter for WeAct CH32X035F8U6

**v0.1 experimental bench build.** Compiled and host-tested. Physical USB enumeration, erase/program timing, reboot, Windows drivers and analog accuracy remain unverified. Use a spare board.

[Download the ZIP](ATLAS-WeAct-UF2-v0.1.zip) · [Windows USB and wiring instructions](README.txt) · [WeAct schematic](WeAct-schematic.pdf)

Use loader.bin once through WCH USB ISP. Then copy ATLAS-Voltmeter.uf2 to ATLAS035. Open Voltmeter.html locally. PA0 measures voltage. Ground PA1 during power-up to re-enter ATLAS035. KEY selects factory ISP.

## Design

This independent port uses Adafruit TinyUF2 ghostfat, MSC and descriptor code, the TinyUSB WeAct BSP and WCH SDK. Seeed recovery kit 1.0.2 contains compiled BIN and HEX images. No Seeed bootloader image was used here. The dashboard adapts the [original ATLAS voltmeter](https://randosy.github.io/project-atlas/atlas/one-dollar-laboratory/voltmeter/).

| Flash offset | Purpose |
|---|---|
| 0x0000–0x5FFF | 24 KiB reserved for loader |
| 0x6000–0xF6FF | 151 application pages of 256 bytes |
| 0xF700–0xF7FF | Completion record and image CRC |

Only use this kit's UF2 profile. The private family value 0xA735F806 and little-endian CRC32 in bytes 288–291 of each sector distinguish these builds. The CRC covers the FF-padded image. Generic converters and XIAO binaries are incompatible. The loader checks address against block index, invalidates the completion record before writing, verifies each page, then checks the whole image before committing. CRC detects damage and provides no authentication. Use trusted firmware only. USB IDs CAFE:4035 and CAFE:4135 are experimental placeholders for bench use. Obtain assigned IDs before product distribution.

## Rebuild and test

In a fresh folder under Linux or WSL, use Bash, GNU sed, curl, tar, Python 3, host GCC and a bare-metal RV32IMAC GCC with newlib and binutils. From the extracted kit directory run the following. Dependencies are downloaded beside the kit at the revisions in dependencies.sh.

    bash dependencies.sh
    CROSS=riscv32-esp-elf- bash build.sh
    bash test.sh
    CHROME=/path/to/chromium python3 test_browser.py

Built with Espressif GCC 15.2.0 targeting generic RV32IMAC with Zicsr and Zifencei. Override CROSS for other compatible toolchains. build.sh generates obj/fat.c from the upstream source, inserts block validation and readback CRC, and relocates the application linker script. meter.bin is an intermediate only. The browser test requires Python Playwright and Chromium. Check downloaded files before rebuilding with sha256sum -c SHA256SUMS.

## Test record • 28 December 2026

- Both firmware images linked. Reset entries at 0 and 0x6000. USB and SysTick vector addresses checked.
- Host GCC ran the actual patched TinyUF2 write path against memory-backed flash. Reverse-order blocks succeeded. Wrong family, boot-region target, incomplete copy, duplicate counting and payload corruption were checked.
- Chromium 143 and Playwright ran the local dashboard with a mock Web Serial stream. Midpoint simulation, split input, rejection of 4096, 0007 and 4095 readings, disconnect and tab access passed.
- Hardware acceptance remains open. Follow README.txt and record observations before classroom use.

[WeAct board](https://github.com/WeActStudio/WeActStudio.CH32X035CoreBoard) · [TinyUF2](https://github.com/adafruit/tinyuf2) · [TinyUSB](https://github.com/hathach/tinyusb) · [WCH SDK](https://github.com/openwch/ch32x035)

See included MIT notices. WCH SDK code and derived binaries are for WCH microcontrollers. Schematic courtesy of WeAct Studio.
