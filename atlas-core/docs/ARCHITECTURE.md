# ATLAS Core — Architecture and integration strategy

## 1. Purpose

The recurring work is not a set of unrelated applications: define a physical or computational question, acquire evidence, analyze it against a model, assess sufficiency and publish. ATLAS Core preserves these functions while allowing sensors, processors, transports and analytical methods to evolve. Experience before equation; Need before Technology; Capture → Analyze → Publish. Reliability and calibration are part of the process, not decorative features.

## 2. Capability inventory from the estate

| Strand | Existing or intended contribution | Common capability | Retain locally |
|---|---|---|---|
| MathBot / Bargain Bin Robotics | Encoder, range, time, motion profiles, scan matching | Timestamped channels, calculus, prediction/residual, calibration, comparative trials | Motion command validation, physical approval, clearance, vendor firmware |
| SQM+ / Fair Fitness Testing | IMU, gait/step detection, timed walk, FFT, individual baselines | Signal analysis, session metadata, trends, quality and reproducible reporting | Placement, gait algorithms, clinical interpretation and device controls |
| SDL / CORE10–12 | Temperature, weight, distance, optical spectra, frequency, physical experiments | Channel descriptors, calibration, charts, experiment definitions, uncertainty | Sensor-specific acquisition and timing |
| ATOM coprocessor / Pico / MSP430 | Wireless telemetry, deterministic I/O, timing and calibration | Transport interfaces, capability discovery, timebase provenance | MCU implementation, pins, interrupts, deterministic deadlines |
| IAS / MicroMonitor | Zigbee/MQTT events, heartbeat, diagnostics, verification | Event and device-health contracts, evidence export, assurance lifecycle | Privacy, continuous services, escalation and verified recovery |
| Circuits to Genomes / Augmented Investigator | Research datasets, computational pipelines, control groups and provenance | Dataset identity, analysis configuration, validation and reproducible publication | Domain pipelines, genomic coordinate systems and scientific hypotheses |
| Project ATLAS | Curriculum, exhibits, archive, public documentation | Versioning, distribution, reference datasets, release manifests | Editorial and pedagogical choices |

These are integration targets, not assertions that every listed feature is presently implemented. Current source extraction starts from MathBot's v0.3 motion-record structure; all other reference sessions are synthetic.

## 3. Layered contract

- Presentation: instrument-neutral browser tabs, chart primitives, unit-aware channels, controls and export. The v0.1 dashboard is a first implementation, not yet a reusable UI package.
- Inquiry: questions, independent references, predictions and experiment specifications. Store these with the evidence; do not hard-code a model as the observed result.
- Analysis: pure functions with no device, DOM or network dependency. Test against analytical examples and reference datasets.
- Assurance: input validation, calibration, quality flags, fault/heartbeat state, data completeness, verification after correction. Do not confuse a missing event with absence of activity.
- Data: versioned sessions, channel descriptors, explicit units and provenance. Later add event, dataset, run and calibration identifiers.
- Adapters: local protocols normalize data into the common contract. Keep commands and transport acknowledgements distinct from measurements. No uniform remote motion interface until device-specific safety gates are proven.

## 4. Responsibility boundaries

An instrument adapter must declare supported channels, units, sampling mode, clock source, valid ranges, capabilities and firmware version. It may support capture but not necessarily actuation. The common engine must not fabricate missing measurements or unsupported features. A timestamp expressed in milliseconds is not automatically synchronized across instruments; use monotonic device elapsed time, record clock domain and synchronization uncertainty separately.

IAS's always-on service needs durable state, event deduplication, heartbeat semantics, detection/diagnosis/resolution and repair verification. It must remain independent of a browser tab or internet outage. The generic workbench must never be mistaken for an emergency monitor. SQM+ needs individual baseline and uncertainty information; do not derive a validated mobility score from a generic FFT peak. MathBot needs local bounded commands and physical cancel. C2G uses dataset/pipeline records rather than forcing biological research into time series.

## 5. Adoption plan and acceptance gates

| Phase | Integration | Evidence required |
|---|---|---|
| 0.1 | Core library and read-only workbench; MathBot motion import | Numerical tests, synthetic labeling, published docs |
| 0.2 | MathBot notebook and SQM+ adapters | Real exports, unit checks, side-by-side legacy results |
| 0.3 | SDL and ATOM transports, capability contracts | Sensor-specific calibration, timestamp/packet-loss tests |
| 0.4 | IAS events and independent assurance service | Heartbeat and fault injection, persistence, false positives, recovery verification |
| 0.5 | Research dataset/run manifests, AI-assisted inquiry | Reproducible results, explicit data provenance, human approval |
| 1.0 | Stable interfaces and tested deployment profiles | Hardware and software acceptance reports, versioned migration |

Do not replace existing programs in one operation. First adapt their exported evidence, compare identical analyses, then extract proven components, and only then replace a narrow subsystem. Preserve old revisions and rollback paths. Choose one actual artifact from each project and validate its schema before declaring compatibility.

## 6. Common design principles

Prefer a dependency-light browser and pure numerical libraries. Embedded firmware should remain compact and deterministic; host-side analysis can be more powerful. Use fixed, documented versioned schemas rather than implicit conventions. Never mix synthetic and empirical evidence without visible provenance. Do not silently convert units or interpolate missing measurements. Independent reference tests establish accuracy; repeated readings alone establish repeatability. Every published conclusion should retain its original inputs, analysis version, parameters and exclusions.

## 7. Preservation

The authoritative versioned source is in Project ATLAS. A separate repository is desirable once it can be created; the current subtree is portable. Keep release notes, source, regression tests, operator guides and data examples together. Long-term preservation also requires an independent archive and explicit reuse/license terms; GitHub hosting is not permanent by guarantee.
