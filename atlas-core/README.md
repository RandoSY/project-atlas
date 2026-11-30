# ATLAS Core 0.1.0

**A common infrastructure for inquiry.** Develop once, deploy repeatedly.

ATLAS Core is the shared engineering foundation for Project ATLAS, not a replacement for its existing instruments. It starts with a tested numerical library, versioned measurement contracts, a common browser workbench, synthetic reference datasets and a MathBot motion-record importer.

## Start here

Download or clone Project ATLAS, then open `atlas-core/dashboard/index.html` in a modern browser. No installation or external services are needed. Keep the directory structure intact. Select MathBot, SQM+, SDL or IAS, select a channel and explore Capture, Analyze, Calibrate, Publish and Architecture. All built-in data are synthetic. Import a compatible session JSON or an individual MathBot v0.3 motion record. Run regression tests with `node atlas-core/tests/core.test.js` (Node 18+).

## Documentation

- [Architecture and integration](docs/ARCHITECTURE.md) — capabilities derived from the existing projects, component boundaries, migration strategy.
- [Operator guide](docs/OPERATOR.md) — installation, analysis, calibration, export and troubleshooting.
- [Data contract and API](docs/DATA_CONTRACT.md) — schema, units, provenance, numerical functions and extension rules.
- [Validation and maintenance](docs/VALIDATION.md) — regression results, acceptance gates, versioning and preservation.

## Status

Prototype 0.1.0: shared analysis, reference sessions, import/export and dashboard implemented; no direct hardware transport, remote motion control, medical validation, automated assurance or genomic workflow yet. The existing projects are unchanged. The design deliberately keeps independent firmware and safety policies local to their devices.

Source: [Project ATLAS](https://github.com/RandoSY/project-atlas) · [MathBot](https://github.com/RandoSY/MathBot) · [Circuits to Genomes](https://github.com/RandoSY/circuits-to-genomes).
