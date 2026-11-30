# ATLAS Core — Operator guide

## Quick start

1. Obtain the entire atlas-core directory from Project ATLAS; keep dashboard/, src/, tests/, schemas/ and docs/ together.
2. Open dashboard/index.html in current Chrome or Firefox. The dashboard is local, dependency-free and read-only with respect to hardware.
3. Select a reference instrument. MathBot models a 30 cm target, SQM+ a periodic acceleration signal, SDL a cooling curve and IAS binary activity/heartbeat observations. All are synthetic; they do not demonstrate sensor or device performance.
4. Select a measurement channel. Same-unit overlay never places different units on the same scale.
5. Analyze: choose statistics/regression, derivative, integration or FFT. Select stride 1, 2, 5 or 10. Integration supports trapezoid or left rectangles. FFT requires 8–8192 complete, uniformly sampled observations; the engine uses the first power-of-two block, mean removal and Hann window.
6. Calibrate: enter independent reference/instrument pairs as comma-separated numbers, one pair per line. Use common units. Bias = instrument minus reference. SD measures residual spread; MAE and RMSE describe discrepancies. The prefilled values are examples. Entered pairs are marked unverified. No correction is applied automatically.
7. Publish: add investigator, hypothesis, conditions, reference, exclusions and interpretation. Download raw session JSON, long-form CSV and analysis JSON report. Raw exports preserve the original evidence; report retains selected analysis, parameters and calibration. Save before closing.

## Importing data

Choose Import JSON. The workbench accepts a single atlas.session.v1 object or one MathBot v0.3 motion record (kind motion). To import from a MathBot notebook export, open its records array and save the desired individual motion record as JSON. The adapter calculates position from initial wall range minus current range and keeps reported velocity. Synthetic origin stays synthetic; other records are marked imported with original provenance in source metadata. It does not validate the actual physical origin. SQM+, SDL and IAS legacy formats do not yet have dedicated importers.

A session can contain at most 100,000 samples, 64 channels and 100,000 events. The UI restricts uploaded JSON to 20 MB. Files are processed locally; no data are transmitted. Avoid entering personal health or occupancy records into public repositories. The browser session is not persistent; exports are required to preserve work.

## Interpretation

Use sample standard deviation only with at least two valid samples. Derivatives use actual timestamp differences; gaps break intervals. Integral area refers only to observed intervals; coverage and gaps are reported. FFT results report bin resolution and a peak, not a validated physiological cadence or diagnostic result. A straight-line regression does not prove a model. Calibration is not a substitute for independent accuracy testing.

## Troubleshooting

- Blank dashboard: keep src/core.js in the expected relative location, inspect browser console, try a current browser.
- Rejected import: verify schema, strictly increasing elapsed time, declared channel IDs, finite numeric values or null, supported provenance.
- FFT unavailable: choose a complete uniformly sampled channel or acquire a new record; do not fill missing observations with invented data.
- Empty graph: select a channel with valid samples.
- No hardware connection: expected for v0.1. Use existing MathBot, SQM+, SDL or IAS software for acquisition and control.
- Lost work: reload clears local state; export first.

## Example exercises

MathBot: select position, differentiate and compare with velocity; compare against ideal model. SQM+: select accel and FFT; explain spectral resolution and peak frequency. SDL: select temperature, inspect time series and derivative; compare with ambient. IAS: inspect activity and heartbeat flags; note that reference events cannot validate real occupancy or safety. Use the same dashboard and numerical functions for every example.
