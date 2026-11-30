# Data contract and numerical API — v0.1

The stable initial session contract is atlas.session.v1. See schemas/session.schema.json for structural validation and src/core.js for runtime semantic validation. The runtime validator rejects non-monotonic sample times, duplicate channel IDs, unknown sample channels and nonfinite values. Structural schema alone does not express all of those constraints.

Example:
```json
{"schema":"atlas.session.v1","id":"demo-001","instrument":"MathBot","device":"Alvik reference model","experiment":"Constant velocity","provenance":"synthetic","channels":[{"id":"position","label":"Displacement","unit":"cm"}],"samples":[{"t_ms":0,"values":{"position":0}},{"t_ms":1000,"values":{"position":9.8}}],"events":[]}
```
This is an illustrative synthetic example. Required fields: schema, id, instrument, device, experiment, provenance, channels, samples. Provenance: synthetic, measured (a source claim, not independent verification), imported. Optional source metadata, events and other metadata are preserved. Channel IDs unique; unit must be explicit, use 1 for dimensionless. Sample times strictly increasing and nonnegative in one elapsed clock domain; values finite numbers or null; absent channel is also missing. Events can share timestamps but must be ordered and carry type. Do not use event count as a proxy for duration. Future event/dataset contracts will be separate where appropriate.

## JavaScript API

Browser global AtlasCore or CommonJS require('./src/core.js'). All functions synchronous, no networking.

| Function | Contract |
|---|---|
| validate(session) | Returns same validated object or throws |
| points(session,id) | [seconds,value or null] pairs |
| stats(values) | n, mean, min, max, median, sample SD; null when undefined |
| derivative(points,stride) | midpoint time, finite difference; null across gaps |
| integrate(points,stride,method) | points, area, covered_s, gaps; left or trapezoid |
| regression(points) | n, slope, intercept, r2 or null for degenerate x; constant y has null R² |
| spectrum(points) | Hann-window amplitude bins, n, dt_s, resolution_hz, peak_hz |
| calibration(pairs) | n, bias, repeatability_sd, mae, rmse, fit |
| csv(session) | quoted long-form measurements with explicit missing quality; formula-like string cells escaped |
| fromMathBot(record) | normalize individual v0.3 motion record, preserve provenance |
| fixture(name) | deterministic synthetic reference for MathBot, SQM+, SDL, IAS |

Numerical methods assume valid time-ordered points from points(); callers supplying arrays directly must ensure valid timestamps and finite values or null. Derivative and quadrature skip intervals containing missing samples and retain null at gaps; area across covered intervals is not a complete integral. FFT requires uniform timestamps to within 1% of mean sample interval; mean removed, Hann window, first largest power-of-two block. Frequency resolution = 1/(N Δt); no claim of sub-bin estimation. Calibration pairs are reference then instrument, same units. No automatic unit conversion, filter, uncertainty propagation or correction is included yet.

Report export uses atlas.report.v1 with software version, timestamp, investigator, notes, original session, analysis selection and calibration. Session JSON is authoritative; CSV is a convenient tabular view. Preserve source evidence alongside reports. Schema changes incompatible with existing records require new schema identifiers and migration tests.
