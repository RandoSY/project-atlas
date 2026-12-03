# Tiny to Titan — Digispark physical target (v0.2)

**Target:** ATtiny85 Digispark-compatible micro-USB module, as pictured in the exhibit. Board variants differ. Verify the MCU, clock, installed bootloader and pin labels before running.

## Why this board
The open-source [Micronucleus](https://github.com/micronucleus/micronucleus) USB bootloader and host uploader accept ordinary compiled AVR firmware. They are not a proprietary HID programming requirement, and the bootloader does not provide an application serial port. The same board can run Arduino C++, standalone AVR C/C++ or assembly-generated Intel HEX; ISP is a separate option if reset and ISP are accessible. Do not erase or upgrade the existing bootloader or change fuses for this exercise.

## Connect and run with Arduino IDE
1. Add this Boards Manager URL: https://raw.githubusercontent.com/ArminJo/DigistumpArduino/master/package_digistump_index.json
2. Install Digistump AVR Boards; select the Digispark ATtiny85 board and clock matching your module (commonly 16.5 MHz). Install the documented Micronucleus driver if needed on Windows.
3. Download TinyToTitanDigispark.ino, put it in a folder named TinyToTitanDigispark, and open it in Arduino IDE. It is self-contained.
4. Connect P0 to RX on a **5 V logic-compatible USB-to-TTL serial adapter**, and GND to adapter GND. Leave adapter TX and power disconnected. Power the Digispark via its own micro-USB cable. Do not connect P3/P4 (USB data) or P5 (reset/fuse dependent). If the receiver is only 3.3 V tolerant, use a proper level shifter.
5. Open the receiver terminal at 9600 baud, 8 data bits, no parity, 1 stop bit, no flow control. Unplug the Digispark itself, click Upload, and reconnect when the uploader requests it. The bootloader runs first, then the application emits 32 rows once. To repeat, unplug/replug the Digispark while the serial receiver stays connected. Save the rows as tiny.txt.

## Standalone AVR toolchain (no Arduino core)
Use a known AVR-GCC toolchain and the Micronucleus uploader compatible with the installed bootloader. These are example commands for a confirmed 16.5 MHz board; change F_CPU to match the actual configured clock.
```sh
avr-g++ -x c++ -mmcu=attiny85 -DF_CPU=16500000UL -std=gnu++11 -Os -Wall -Wextra TinyToTitanDigispark.ino -o tiny.elf
avr-objcopy -O ihex -R .eeprom tiny.elf tiny.hex
avr-size tiny.elf
micronucleus tiny.hex
```
Start the uploader before connecting the Digispark. Check the reported available application flash against the firmware image; the bootloader consumes part of the 8 KB flash. No fuse writes or bootloader replacement are required. The same uploader can accept a compatible assembly-generated HEX file, but an assembly implementation is not included in this revision.

## Capture and verify
The same 65 cells × 32 rows (including the initial seed), Rule 30, zero exterior boundaries, center seed and double buffers are used in the exhibit browser, Wokwi and CUDA. The two buffers consume 130 bytes of the 512-byte SRAM, before stack and other state. Compare every row using the exhibit Verify & Scale tab or:
```sh
python verify.py tiny.txt
```
On a desktop with g++, the same computational code can be tested without AVR registers:
```sh
g++ -x c++ -DHOST_TEST -std=c++11 -Wall -Wextra TinyToTitanDigispark.ino -o tiny-host
./tiny-host > tiny.txt
python verify.py tiny.txt
```
The UART is nominal; if the terminal shows garbage, check the clock, wiring and receiver voltage first. The serial output time is not compute time. A USB-only runtime transport would require a separate DigiUSB implementation and host software, not merely the USB bootloader.

**Evidence:** Reference pattern independently compared against the exhibit's expected.txt during authoring. AVR build, flash, hardware output, serial timing and physical GPU comparisons remain unverified. Report the actual toolchain, clock and hardware capture before claiming a target result.
