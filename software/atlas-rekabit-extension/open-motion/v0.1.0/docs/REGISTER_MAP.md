# Open Motion v0.1 protocol specification

I2C 7-bit 0x08. Write register index then one or more data bytes; pointer increments modulo 256. Read by writing index, repeated START, reading bytes. No register transaction is implicitly atomic except one byte; extension staged commit/snapshot support provides coherence. Unmapped reads return 0; unmapped writes ignored. All integers little endian; signed values use two's complement. Host must verify 0x00=A1 and 0x10=A7 before extension operations.

| Address | Access | Definition |
|---|---|---|
| 00 | R | Private preview revision A1 (not factory revision) |
| 01-04 | RW | Servos, 0 disabled, 50-250 position code, proposed 10 us/code |
| 05-08 | RW | M1A/M1B/M2A/M2B, 0-255; both nonzero -> zero output; renew lease |
| 09-0B | RW | Legacy threshold bytes retained, not applied |
| 0C | R | VIN in tenths of volt, supplied by HAL |
| 0D-0F | R | Power on, low battery, overvoltage; nonzero true |
| 10 | R | Extension ID A7 |
| 11 | R | Core capabilities 0F: quadrature, snapshot, PI, watchdog; not hardware validation |
| 12 | RW | Read encoder enabled; write bit0 enable, bit1 disable, bit2 reset counts/errors (idle only); if both enable/disable set, enable wins |
| 13 | R | Snapshot flags: bit0 enabled; bit1 left error; bit2 right error |
| 14-17 | R | Snapshot left count (signed interpretation, modulo 2^32) |
| 18-1B | R | Snapshot right count |
| 1C-1D | R | Snapshot left velocity (signed counts/20 ms) |
| 1E-1F | R | Snapshot right velocity |
| 20-23 | RW | Staged signed int16 left/right target counts/20 ms |
| 24-27 | RW | Left Kp, Ki, right Kp, Ki; unsigned Q4.4, idle only; defaults 16,0,16,0 |
| 28 | RW | Read active mode; write pending mode 0 off, 1 open, 2 velocity |
| 29 | RW | Read latched faults; write C3 clears if power ready and off |
| 2A | RW | Lease in 20 ms ticks, 5-100; idle-only config; write 0 heartbeat; default 25 |
| 2B | W | 01 snapshot; 02 commit staged mode and targets; E0 stop/clear commands |

Fault mask: 01 power; 02 watchdog; 04 encoder invalid transition (3 accumulated while in velocity mode); 08 invalid command; 10 timing/bus failure; 20 stall (25 ticks with nonzero target and zero velocity). Faults clear motor and servo commands; clearing a fault never restarts motion. Stop E0 also clears servo commands. Watchdog applies to motor modes, not servo-only operation. Open mode is entered automatically on legacy motor writes while healthy, except during velocity mode. Legacy MakeCode programs that issue one command and never refresh it will stop after the lease; this deliberate incompatibility must be resolved before a drop-in claim.

Servo conversion: upstream position*20/18+50; 90 degrees => 150; physical pulse interpretation is a hypothesis. The hardware adapter must guarantee a safe H-bridge truth table including the physical brake/coast distinction, independent power cutoff and PWM timing. No such guarantees exist in this preview.
