# Chemical startup v0.1

A self-contained, browser-based first encounter with autocatalytic feedback. Open the Atlas exhibit or serve this directory using `python -m http.server` and open its index page via HTTP (ES modules may not work from file://).

The illustrative rate law is dx/dt=(b+cx)(1-x). Ordinary control sets c=0; both conditions share b, initial state and reference equilibrium. Three presets compare basal startup, zero initial product without a basal route, and a 2% seed. The exact analytical solution is used. No external dependencies, GPU, or real chemistry calibration. This is an educational reduction of the Paper 4 inquiry, not an additional research finding.

Tests: initial value; ordinary analytic baseline; feedback accelerates startup; no basal route or seed means no startup; seed enables feedback; seed alone without catalysis or basal route is unchanged; half-time exact; zero feedback identical; bounded concentrations. Model checks executed in JavaScript prior to commit; browser interaction and deployment require live verification. No changes to original preprint PDF.

Published entry point: https://randosy.github.io/project-atlas/atlas/circuits-to-genomes/chemical-startup/ . Atlas deployment is triggered by changes under web/atlas.
