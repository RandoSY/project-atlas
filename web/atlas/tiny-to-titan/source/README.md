# From Tiny to Titan | Project Atlas v0.1
One algorithm. Two architectures. One computational principle.

## Inquiry
Can a binary computational rule preserve its behavior across radically different hardware? Predict, capture, analyze, publish. Rule 30; 65 cells, zero exterior neighbors, single center seed at index 32, synchronous generations. Display the initial row plus 31 updates. # means 1, . means 0. Separate old and new buffers. All C++ targets share rule.hpp.

## Reference
g++ -std=c++11 -O2 -Wall -Wextra reference.cpp -o reference
./reference > reference.txt
diff -u expected.txt reference.txt

Expected output follows the equivalent Boolean expression L XOR (C OR R). The desktop reference checks all eight neighborhoods. This is not physical target evidence.

## ATtiny85
Parts: DIP-8 ATtiny85, breadboard, regulated supply matching USB-TTL receiver logic voltage, 100 nF decoupling capacitor, ISP programmer, USB-TTL serial receiver. VCC pin 8; GND pin 4; capacitor across power; PB3 pin 2 to adapter RX, shared ground. No RS-232 voltage levels or adapter TX. RESET pin 1, MOSI pin 5, MISO pin 6, SCK pin 7 for ISP. Avoid conflicting power supplies. Configure actual clock for 8 MHz with documented programmer procedures; factory clock division may yield 1 MHz. No fuse command supplied.

avr-g++ -mmcu=attiny85 -DF_CPU=8000000UL -std=gnu++11 -Os -Wall -Wextra attiny85.cpp -o tiny.elf
avr-objcopy -O ihex -R .eeprom tiny.elf tiny.hex
avr-size tiny.elf
avrdude -c usbasp -p t85 -U flash:w:tiny.hex:i

The avrdude command is an example for USBasp only. Open serial capture at 9600 8N1, no flow control, reset chip, save 32 rows as tiny.txt. Normalize CRLF before comparing to expected.txt. Software UART is nominal; internal oscillator error may require calibration. No target timing evidence yet.

## CUDA
Install a compatible CUDA toolkit and driver. H100 is a reference platform; any compatible NVIDIA GPU suffices. Choose architecture flags as appropriate (e.g. -arch=sm_90 for H100 with compatible toolkit).

nvcc -std=c++17 -O2 titan.cu -o titan
./titan > titan.txt
diff -u expected.txt titan.txt
./titan --scale

GPU checks each small row against serial reference. Scaling mode: 1,048,576 cells, 1,024 updates = 1,073,741,824 cell updates. CUDA events time GPU sequence including launches but excluding initial and final transfers and CPU verification. Final row verified by serial CPU. Single seed leaves most of wide grid zero; explore distributed seeds as extension. Not optimized. Compare compute-only times using AVR timer/GPIO instrumentation (not implemented); UART is not computation time.

## Evidence
Record exact rows, target identity, clocks/toolchain versions, memory, measured time window and throughput, verification result. Try Rule 90 and 110 by changing rule in all builds. Compare boundary conditions and seed distributions. Publish mismatches rather than suppressing them. Browser model is not hardware evidence. Desktop reference passed earlier local verification; AVR/CUDA builds and target runs remain unverified. This demonstrates preservation of a specified computation, not architectural equivalence or a biological result.

References: https://www.microchip.com/en-us/product/ATTINY85 ; https://mathworld.wolfram.com/Rule30.html ; https://docs.nvidia.com/cuda/cuda-programming-guide/
