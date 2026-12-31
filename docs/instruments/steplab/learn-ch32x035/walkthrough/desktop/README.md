# Repeat the desktop checks

In the repository checkout, run `bash docs/instruments/steplab/learn-ch32x035/walkthrough/desktop/run.sh` with Bash and g++ (C++11). This supplementary harness is in GitHub. The smaller check.cpp test is also in the offline pack.

The headers here are test doubles only. Keep them out of Arduino libraries and sketch folders. Programs 01 through 09 receive a syntax check. Both editions of 10 run the actual sketch loop using a simulated clock, constant ADC input, synthetic accelerometer readings, captured serial output and MOCK_FLASH. The display and output pins are stubs. These checks do not exercise USB, physical controls, linker layout, timing on the board, flash electronics or walking accuracy.

## What to observe

The test sends START, produces one movement before and one after MARK, then sends STOP. Look for two LAP rows of one step each. The same raw ADC input (2243) leads to different limits on the two carriers. Expect 80 mg on B2-R1 and 192 mg on Run 1. This is why you must select the right edition.

To exercise the startup scan, the test clears the last report and its save flag, calls setup again and checks the ID before the next walk. The process and mock bytes stay alive. This is a partial restart simulation, not a physical power cycle. The clock then advances in 1 ms increments through a 5-second countdown and a 360-second stationary trial. Expect zero missed sampling slots on that timed trial.

The final checks exercise the original host test and the 39-threshold and slot validation checks described in the reader. All passed on 31 December 2026. Always export existing records before installing a sketch. Verify save, restart and retrieval on the intended carrier.
