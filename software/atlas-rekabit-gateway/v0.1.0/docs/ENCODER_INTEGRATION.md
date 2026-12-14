# ROOT RT0 wheel encoder integration — proposed, not implemented

## Design intent

Retain the existing REKA:BIT PIC16F1827 motor control, servo and power features. Add independent left/right optical wheel feedback to permit closed-loop speed, distance, heading and odometry for a differential-drive ROOT RT0-compatible chassis. Prefer a Cytron-supported PIC firmware extension; fall back to an external encoder counter or micro:bit-side acquisition if no spare PIC pins are available.

## Questions for Cytron engineering

- Is the full REKA:BIT schematic available, including board revision and ICSP pads (MCLR/VPP, PGC, PGD, VDD, VSS)? Which PIC pins are unused, routed to accessible pads, or available for encoder input without interfering with current features?
- Is the original PIC firmware source or a factory HEX recovery image available? Is the device code-protected? Would Cytron consider supplying an encoder-capable firmware build or documenting a supported expansion path?
- Can the PIC acquire two optical encoder signals (one per motor), or four signals for quadrature? What edge rate, voltage levels, pull-ups, filtering and interrupt/timer resources are supported? Are inputs compatible with 3.3 V logic?
- Could new I2C registers expose signed cumulative counts, atomic left/right snapshots, optional speed and status while retaining the existing 0x08 address and register behavior? What firmware revision and register allocation would be appropriate?

## Suggested interface contract (NOT existing REKA:BIT registers)

- Two signed 32-bit cumulative count values, left and right; defined positive direction.
- Atomic snapshot containing both counts and a sample timestamp or monotonically increasing sample sequence.
- Report encoder mode (single channel or quadrature), overrun/error status, firmware capability/version, and an explicit reset operation if needed.
- Choose register addresses with Cytron, not by assuming presently undocumented addresses are free.
- Maintain original motor, servo, power and safety register semantics. Start with motor outputs disabled. No PIC erase or reflash until verified factory recovery and electrical documentation are available.

Single-channel optical encoders can measure pulse count and speed but cannot independently determine direction; motor command direction is only an approximation during reversal/coasting. Quadrature is preferable for reliable signed odometry. Measure wheel diameter, track width, counts per wheel revolution, maximum pulse rate and motor polarity on the actual chassis. Optical sensors may require Schmitt-trigger conditioning and suitable pull-ups depending on the circuit. No specific PIC pad assignment is known.

For wheel count increments dL and dR, wheel circumference C and counts/revolution N, travel increments are sL=C*dL/N and sR=C*dR/N. Center travel=(sL+sR)/2; heading change=(sR-sL)/track width in radians. Use signed counts and calibrated effective wheel dimensions. Test on a raised chassis, then a marked floor. Add stall detection, timeout, current/power supervision and physical emergency disconnect before enabling autonomous motion.

The included root_rt0 profile is a protocol preview with motor actuation disabled by default. It does not claim distance or angle completion without feedback. The actual ROOT IDE connection and embedded build have not been validated.
