# Verification, release and maintenance

## Tested foundation

Twelve regression cases passed in a JavaScript harness executing the same library and assertions: four fixtures, invalid time/channel rejection, statistics/missing, derivative/integral, gap coverage, regression, known FFT 1.5625 Hz, invalid FFT timestamps/missing values, calibration, MathBot import provenance, safe CSV/missing, invalid stride. Run the real Node suite with node tests/core.test.js from atlas-core (Node 18+). Browser JavaScript syntax checked; actual graphical rendering, browser file import/export and physical hardware are not yet validated. No direct hardware access or actual empirical sessions were tested.

## Acceptance checklist

1. Clone/extract source and run tests in Node; record version and output. Verify the dashboard opens in Chrome and Firefox with no network requests.
2. Exercise every reference instrument, every analysis mode and tab. Verify known derivative/integral examples, SQM+ synthetic 1.5625 Hz peak, and calibration residuals. Use a missing-value fixture and check plot discontinuities and coverage.
3. Import a real MathBot motion record; compare position and speed with the original MathBot notebook. Check negative, null, unknown channel and invalid timestamps. Check JSON/CSV/report exports with independent parser.
4. Resize to mobile and desktop; inspect focus, keyboard navigation, accessibility and panel overflow. Do not declare actual browser validation until done.
5. Before any device adapter, record exact firmware, clock, units, sample rate, packet loss, calibration and repeatability. Compare outputs with existing application. For motion: independently validate local emergency interruption, watchdog and safe physical constraints. For IAS: test persistent events, heartbeat failure, power/network loss and repair verification. For SQM+: validate measurement against independent reference and avoid unsupported clinical claims.
6. Review privacy before storing or publishing personal records. Keep raw data, version, parameters and exclusions with each report.

## Maintenance rules

Use versioned commits; add regression tests for every corrected bug. Changes to the contract need compatibility fixtures. Do not overwrite the evidence or retag a prior release. Separate synthetic fixtures, test outputs and measured results. Keep dependency and firmware versions, build instructions and limitations current. Archive release files, documentation and tests together. Assign responsibility for future decisions and keep a dated changelog. Release progression is based on evidence rather than feature count.

## Current limitations

This is a read-only foundation. No direct hardware adapters, persistent database, synchronized multi-device timing, generalized event state engine, safety watchdog, AI automation, genomic analysis, or production-grade deployment are implemented. The five-tab interface is a first working design. Existing applications remain authoritative for their acquisition and operation. A separate repository was not available through the connector; the project lives in a portable subtree of Project ATLAS.
