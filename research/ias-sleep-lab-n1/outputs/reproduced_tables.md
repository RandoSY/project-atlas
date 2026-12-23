# Reproduced Statistical Tables (Seed = 2026, Block Length = 7 d, B = 5,000)

- **Cohort:** 366 days total, **351 eligible `ok` nights** ({'ok': 351, 'multiple main records': 7, 'missing': 6, 'outside night window': 2}).
- **Complete wear days:** 332 step days (≥14 h), 332 HR days (≥14 h).
- **Primary Pettitt change-point (`awake_min`):** **Day 180** ($K_T = 11619.0$, $p = 1.5e-08$, CUSUM max = 3.252, 7-day block-perm $p = 0.0002$).

## Pettitt & CUSUM Change-Point Tests

| Metric | n | Change-Point Day | Direction | K_T | Pettitt p | max |CUSUM| | Block-Perm p |
| :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| `awake_min` | 351 | Day 180 | increase | 11619.0 | 1.5e-08 | 3.252 | 0.0002 |
| `efficiency_pct` | 351 | Day 180 | decrease | 12051.0 | 3.8e-09 | 3.527 | 0.0002 |
| `wake_hr_rel` | 351 | Day 233 | increase | 14045.0 | 2.8e-12 | 3.4 | 0.0002 |
| `bed_hr_rel` | 351 | Day 236 | increase | 12902.0 | 2.0e-10 | 3.391 | 0.0002 |
| `asleep_min` | 351 | Day 231 | decrease | 6675.0 | 0.0042 | 1.743 | 0.0024 |

## Table 1: Overall & Regime Comparison (Split at Day 180)

| Metric | Overall (n=351) | Regime 1 | Regime 2 | MW-U p |
| :--- | ---: | ---: | ---: | ---: |
| Asleep median (min) | 337.0 | 355.5 | 330.0 | 0.0194 |
| Awake median (min) | 85.0 | 69.0 | 128.0 | 9.7e-10 |
| Efficiency median (%) | 81.0 | 83.7 | 72.9 | 2.3e-10 |
| TIB median (min) | 455.0 | 425.5 | 468.0 | 0.0091 |
| Bedtime median (local) | 00:50 | 00:26 | 01:13 | 5.4e-06 |
| Wake time median (local) | 08:56 | 07:59 | 09:41 | 4.0e-12 |
| Nights <75% eff (%) | 36.5 | 17.1 | 54.7 | — |
| Nights ≥120 m awake (%) | 35.6 | 17.6 | 52.5 | — |

## Table 2: Daytime Activity Predictors (15 Pairs, Bonferroni α = 0.0033)

| X | Y | n | n_nonzero | ρ | 95% Block CI | Naive p | Block-Perm p | FDR q (block) | Bonf? |
| :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: |
| `late_exercise_min` | `bouts` | 350 | 4 | -0.132 | [-0.200, -0.054] | 0.0134 | 0.0076 | 0.1140 | no |
| `late_exercise_min` | `asleep_min` | 351 | 4 | -0.110 | [-0.166, -0.045] | 0.0394 | 0.0202 | 0.1515 | no |
| `day_bpm` | `asleep_min` | 324 | 324 | +0.099 | [+0.007, +0.195] | 0.0754 | 0.0748 | 0.3022 | no |
| `steps_evening` | `awake_min` | 333 | 331 | +0.097 | [-0.029, +0.221] | 0.0778 | 0.0806 | 0.3022 | no |
| `late_exercise_min` | `awake_min` | 351 | 4 | -0.071 | [-0.179, +0.079] | 0.1841 | 0.2064 | 0.6191 | no |
| `steps_day` | `bouts` | 323 | 323 | -0.050 | [-0.157, +0.053] | 0.3712 | 0.3951 | 0.7948 | no |
| `steps_evening` | `bouts` | 332 | 330 | +0.043 | [-0.085, +0.168] | 0.4386 | 0.4499 | 0.7948 | no |
| `day_bpm` | `awake_min` | 324 | 324 | -0.042 | [-0.180, +0.099] | 0.4493 | 0.5045 | 0.7948 | no |
| `exercise_min` | `awake_min` | 351 | 36 | -0.035 | [-0.126, +0.057] | 0.5121 | 0.5285 | 0.7948 | no |
| `steps_evening` | `asleep_min` | 333 | 331 | +0.032 | [-0.074, +0.137] | 0.5597 | 0.5589 | 0.7948 | no |
| `steps_day` | `asleep_min` | 324 | 324 | +0.030 | [-0.070, +0.134] | 0.5919 | 0.5829 | 0.7948 | no |
| `day_bpm` | `bouts` | 323 | 323 | -0.024 | [-0.141, +0.091] | 0.6736 | 0.6853 | 0.8566 | no |
| `exercise_min` | `asleep_min` | 351 | 36 | -0.014 | [-0.116, +0.090] | 0.7892 | 0.7860 | 0.9070 | no |
| `exercise_min` | `bouts` | 350 | 36 | -0.010 | [-0.109, +0.089] | 0.8563 | 0.8584 | 0.9168 | no |
| `steps_day` | `awake_min` | 324 | 324 | -0.007 | [-0.131, +0.115] | 0.9062 | 0.9168 | 0.9168 | no |

## Table 3: Timing, Time-in-Bed & Persistence Predictors

| Pair | n | ρ | 95% Block CI | Naive p | Block-Perm p | Bonf? |
| :--- | ---: | ---: | :---: | ---: | ---: | :---: |
| Time in bed -> Awake | 351 | +0.638 | [+0.576, +0.697] | 2.0e-41 | 0.0002 | YES |
| Wake time -> Awake | 351 | +0.364 | [+0.264, +0.454] | 2.0e-12 | 0.0002 | YES |
| Bedtime -> Asleep | 351 | -0.302 | [-0.389, -0.210] | 7.7e-09 | 0.0002 | YES |
| Prior-night awake -> Awake | 340 | +0.257 | [+0.140, +0.360] | 1.6e-06 | 0.0002 | YES |
| Bedtime shift -> Awake | 340 | -0.102 | [-0.238, +0.033] | 0.0594 | 0.0832 | no |
| Bedtime -> Awake | 351 | -0.234 | [-0.341, -0.133] | 9.5e-06 | 0.0002 | YES |
| Wake time -> Asleep | 351 | +0.319 | [+0.214, +0.427] | 1.0e-09 | 0.0002 | YES |
| Time in bed -> Efficiency | 351 | -0.380 | [-0.467, -0.286] | 1.8e-13 | 0.0002 | YES |

## Table 4: Extreme WASO Autopsy (Top 5 Nights)

| Case Night | Awake | Asleep | Eff % | Bed–Wake | Eve Steps | Eve Peak HR | Ovn Min HR | Mode |
| :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |
| Case Night #1 | 455 m | 285 m | 38.5% | 21:32–09:52 | 499 | 73.2 bpm | 55.5 bpm | Mode A (quiet wake / possible stitching) |
| Case Night #2 | 437 m | 261 m | 37.4% | 00:08–11:46 | 633 | 75.1 bpm | 53.9 bpm | Mode B (late-evening arousal) |
| Case Night #3 | 400 m | 161 m | 28.7% | 22:54–08:15 | 649 | 77.2 bpm | 54.4 bpm | Mode B (late-evening arousal) |
| Case Night #4 | 374 m | 395 m | 51.4% | 23:47–12:36 | 1298 | 74.4 bpm | 54.3 bpm | Mode B (late-evening arousal) |
| Case Night #5 | 362 m | 476 m | 56.8% | 22:51–12:49 | 70 | 67.6 bpm | 57.1 bpm | Mode A (quiet wake / possible stitching) |
