# Lab 10 field notebook | From four peaks to a recovered walk

Use the [numbered code](https://randosy.github.io/project-atlas/atlas/instruments/pedometer/learn/walkthrough.html#p10) alongside this sheet. The examples below came from two distinct desktop simulations. No person walked in either experiment.

## A. Read before modifying

1. Draw two columns labelled walk and last. Send START. Which one changed? During the first walk, REPORT can say EMPTY. It reads last, which is populated on Stop or reconstructed at startup.
2. Send MARK at 1500 ms. What must be reset to avoid double counting? Walk.h line 65 clears part, saves boundary and leaves the whole-walk totals, last decision time and held peak alone. A peak beginning in lap 1 can be decided in lap 2.
3. Predict the result if an 80 mg threshold is raised to 210 while a 122 mg peak is held. The detector uses the limit on the decision sample. It does not freeze a limit at peak time. Vary the knob for discovery and hold it steady for validation.

## B. Reconstruct the desktop session

Run run.sh as described in README.md. In exercise.cpp, 2243 is the input code. The simulator provides 256 Z counts at rest, 340 at 500 and 2000 ms, and zero on X and Y. A 1500 ms boundary separates the movements. The for loop exits with t equal to 3001, so the record lasts 3001 ms. For B2-R1 expect the following selected lines.

```text
IDLE,3448,80
START
MARK,1,1,1500,1,3448,80,323,323,0,0,0,0
SAVED
STOP
REPORT,1,0,3001,2,3448,80,322,323,0,0,0,0
LAP,1,1,1500,1,3448,80,323,323,0,0,0,0
LAP,1,2,1501,1,3448,80,321,321,0,0,0,0
RANGE,80,80
```

Check the totals yourself. Add 1500 and 1501. Add the two counts. Average the two accepted peaks. Why are they different when the inputs were identical? The background estimator retained a little of the first movement. At 340 counts, magnitude rounds to 1328 mg. The first update raises baseline from 1000 to 1005 and the first peak is 323. The later baseline at the second peak is 1007.

Repeat on the Run 1 path. The simulated raw 2243 now maps directly to 2243, producing 192 mg instead of 80. Identical raw codes cannot be compared across these two circuits without considering their endpoints.

## C. Account for every fixed detector

In the separate check.cpp test each 600 ms cycle has 150, 130 and 40 mg peaks. Decisions occur at 60, 180 and 360 ms relative to each cycle. Predict the three bands before checking the assertions.

| Indices | Thresholds, step 10 mg | Counts | Why |
|---|---|---:|---|
| 0–2 | 20–40 | 200 | 40 reaches the limit and the decision is exactly 300 ms after the first |
| 3–13 | 50–150 | 100 | First qualifies, middle cannot add a count, last is too small |
| 14–38 | 160–400 | 0 | All too small |

The first three, next eleven and final twenty-five columns account for all thirty-nine tests. The sweep is per walk. The report does not contain a 41 mg column or 39 separate counts per lap. A fixed live 41 mg walk would supply its own live total. For retrospective experiments log STREAM ON output externally and retain the motion values and timestamps.

## D. Preserve the experiment

Before flashing or writing test walks, export any valuable records. A ninth save can overwrite the oldest of eight slots. Use a test module with no valuable history. Record the module, carrier, trial ID and calibration separately.

1. Use 115200 with a newline. Send STATUS and, on 0.3, DEVICE. Confirm the responses.
2. Use START, produce several observed events, MARK, produce more, then STOP. Record the final report ID and rows. Copy immediately if RAM ONLY or a save error appears.
3. Only after SAVED, request REPORT. After a normal power cycle request REPORT and HISTORY. Compare ID, total, lap durations, limits, sweep and error fields. An old ID after reboot is not a successful recovery of this trial.
4. Test 6MIN separately. Allow the five-second countdown to finish. A stationary trace should complete with a duration of 360000 ms. Verify the actual count and gaps. A duration field alone cannot prove complete sampling.

## E. Make a claim you can defend

| Walker code | Placement | Gait | Trial ID | Fixed limit | Observed | Matched | Missed | Extra | Errors / gaps |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |

Which settings agree with the independent total? Which match the individual events? Report how footfalls were observed and matched. Choose a provisional setting on one walk, then try it on a fresh walk without retuning. Change only placement on the next comparison. A repeated observation is stronger evidence than a single perfect count.
