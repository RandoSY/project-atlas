# Executive Summary — The Quantification of Fairness
**Project ATLAS | Fair Fitness Testing (FFT) | December 19, 2026**

## Executive overview
Fair Fitness Testing has evolved from a technology-assisted fitness assessment into a multidisciplinary investigation of how fairness can be defined, quantified and experimentally evaluated. Pediatric waist-to-height ratio (WHtR) research motivates reconsideration of workload selection for people with different body compositions and functional abilities.

**Research question:** How can we design a scientifically defensible fitness assessment that provides an equitable physiological challenge to individuals with substantially different physical characteristics?

## Scientific architecture
Distinguish three dimensions: anthropometric screening (waist divided by standing height), external mechanical workload (actual mass, rise and cadence), and physiological response (heart rate, recovery, perceived effort and functional capacity). WHtR is an independent central adiposity proxy, not a direct measure of lean mass or a prescription for exercise. It complements established growth assessments.

## Mathematical advancement
Positive gravitational work per ascent is W = mgh. For N complete ascents per minute, P = mghN/60, so N = 60P/(mgh). Four footfalls per cycle imply SPM = 4N. For an experimental lean-mass-normalized target P = k × lean mass, N = 60k × lean mass/(actual mass × g × h). Actual mass always remains in the denominator. The calculation establishes a cadence target, not a physiologically validated optimum. Zero-rise seated exercise requires a different model.

## Competing definitions of fairness
Two fictional participants have the same independently assumed lean mass but different total masses:

| Characteristic | A | B |
|---|---:|---:|
| Height (cm) | 150 | 150 |
| Actual mass (kg) | 40 | 60 |
| Lean mass (kg) | 32 | 32 |
| WHtR | 0.44 | 0.56 |

At a 15 cm rise:

| Model | A (W) | B (W) |
|---|---:|---:|
| Equal cadence, 20 ascents/min | 19.6 | 29.4 |
| Equal power | 30 | 30 |
| Total-mass normalization, 0.8 W/kg | 32 | 48 |
| Lean-mass normalization, 0.8 W/kg | 25.6 | 25.6 |
| Optional BCC, baseline 30 W | 30 | 20 |

Optional BCC defines C = min(1, (assumed lean mass / actual mass) / 0.8) and corrected P = C × baseline watts. The 0.8 reference lean fraction is arbitrary and the reduction-only cap is a conservative modeling constraint. WHtR is not used to estimate lean mass or trigger this correction. The corrected power is a different physical workload, not equal work with a different score.

These coefficients and examples are illustrative, not pediatric exercise prescriptions. None of the models independently establishes equivalent physiological effort.

## Educational significance
The activity applies Richard Lesh's six Model-Eliciting Activity principles:

| Principle | Application |
|---|---|
| Reality | Authentic school fitness assessment problem |
| Model construction | Learners develop workload-normalization rules |
| Self-assessment | Counterexamples and weaknesses |
| Documentation | Reusable technical procedure |
| Generalizability | Previously unseen participants |
| Effective prototype | Transfer to other allocation problems |

Experience before Equation: learners begin with inexpensive tabletop experiments involving water bottles, mass, vertical displacement and time, then construct and challenge mathematical models. Teams deliver a client memo with assumptions, worked cases, counterexamples and validation criteria. Use fictional data rather than collecting classmates' body measurements.

## ATLAS Big Ideas
Conservation of energy (work and energy expenditure); systems and boundaries (external work versus metabolic demand); homeostasis (cardiovascular response and recovery); proportional reasoning; measurement uncertainty; probability and statistics; computational modeling; ethics, accessibility and dignity.

## Research and publication potential
- Educational research: investigate how learners construct definitions of fairness.
- Exercise science: investigate whether alternative workload normalization improves comparability of physiological responses.
- Research software engineering: develop FFT as a configurable instrument for comparing competing models.

These are research directions, not established findings. Research involving children requires appropriate consent, ethical review and clinical safeguards. Simulation verifies software behavior, not clinical validity.

## Implementation status
The extended MEA, interactive workload comparison, pediatric WHtR discussion, schematic illustration and instructional guidance were committed in [7009faad](https://github.com/RandoSY/project-atlas/commit/7009faad59fcf7cc312ce4265279fb65fa8db0e8). The fifth BCC model is now implemented in the exhibit and in [FFT 0.7.0 Android and iPhone source preview](https://github.com/RandoSY/measured-human-performance/commit/d3356409756860cd059640a3cc378fca25358974). The [six-page user guide](https://github.com/RandoSY/measured-human-performance/blob/main/fft/mobile/v0.7.0/downloads/FFT_User_and_Programmers_Guide_v0.7.0.pdf) describes the separate, synthetic-only calculator and CSV export. Kotlin and Swift numerical checks passed and the example CSVs matched. The dependency issue was resolved: [GitHub Actions](https://github.com/RandoSY/measured-human-performance/actions/runs/50558205576) passed the Android build, JVM tests, signature and package/version checks. [Download FFT 0.7.0 Android APK](https://github.com/RandoSY/measured-human-performance/releases/download/fft-v0.7.0-preview/FFT_0.7.0_preview.apk). Native iOS build, device testing, handbook revision and physiological validation remain open. The standard Live protocol remains unchanged.

## Strategic importance
FFT becomes not merely an instrument implementing a mathematical model, but an instrument through which mathematical models themselves can be investigated. This continues Richard Lesh's educational influence within Project ATLAS. The reasoning transfers to energy allocation, healthcare resources and educational accommodations, where equality and equity are not necessarily synonymous.

**Fairness can be operationally defined, mathematically expressed, experimentally investigated and intelligently revised.**

[Fair Fitness Testing exhibit](https://randosy.github.io/project-atlas/atlas/fair-fitness-testing/) · [Exhibit source](index.html)
