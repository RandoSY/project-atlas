---
title: 'IAS Sleep Lab: A Local-First Wearable Sleep-Analytics Program with Unified GUI, CLI, and Read-Only MCP Interfaces'
tags:
  - Python
  - sleep science
  - wearable telemetry
  - Google Health API
  - SQLite
  - Model Context Protocol
  - N-of-1
  - reproducible research
authors:
  - name: Rando Young
    orcid: 0009-0003-1657-0243
    affiliation: 1
affiliations:
  - name: Independent Researcher, Project ATLAS, USA
    index: 1
date: 23 December 2026
bibliography: paper.bib
---

# Summary

`IAS Sleep Lab` is an open-source, local-first Python application and portable single-executable laboratory (Windows x64 and 64-bit Raspberry Pi OS) designed to ingest, audit, store, and analyze longitudinal wearable sleep and activity telemetry from the Google Health API v4. Its defining architectural principle is **one program, three interfaces**: a single shared SQLite ledger and statistical engine simultaneously powers a local browser dashboard (`gui`), scriptable JSON commands (`cli`), and a SQLite-enforced read-only Model Context Protocol server (`mcp`). By enforcing strict provenance separation, honest missing-data semantics (`NULL ≠ 0`), timezone-safe day-to-night alignment, and deterministic synthetic bench validation (`seed=815`), `IAS Sleep Lab` makes personal and N-of-1 longitudinal wearable sleep research reproducible, auditable, and safe for AI-assisted exploratory workflows.

# Statement of Need

Consumer wrist wearables generate multi-year records of sleep architecture, heart rate, steps, and logged exercise, yet independent researchers and N-of-1 investigators face a persistent methodological gap between raw vendor dashboards and heavy research pipelines. Mature open-source tools such as `GGIR` [@Migueles2019] and `pyActigraphy` [@Hammad2021] excel at processing raw tri-axial accelerometry files, but do not solve OAuth 2.0 native-app ingestion from modern cloud health APIs or provide structured read-only interfaces for large language model (LLM) auditing. Conversely, ad-hoc spreadsheet exports and conversational copy-pasting of health summaries into AI assistants routinely introduce silent errors: conflating missing wear hours with zero activity, mixing phone-derived and watch-derived totals, misaligning midnight-crossing sleep episodes across daylight saving time (DST) transitions, double-counting overlapping workouts, and over-interpreting spurious associations driven by sparse predictors or serial autocorrelation.

`IAS Sleep Lab` fills this gap by providing a lightweight, self-contained, FAIR4RS-aligned [@Barker2022] research instrument focused on **ingestion integrity, transparent local archiving, and defensible exploratory analysis** rather than proprietary scoring.

# Software Architecture and Methodological Safeguards

![Four-tier architecture of IAS Sleep Lab showing Google Health API v4 OAuth 2.0 + PKCE ingestion, the local SQLite ledger, the shared Spearman analysis engine, and the unified GUI, CLI, and read-only MCP interfaces.](fig_architecture.png)

As illustrated in the system architecture diagram above, `IAS Sleep Lab` separates cloud authentication from analytical execution across four layers:

1. **OAuth 2.0 + PKCE Native Ingestion (`ias.py`, `desktop.py`):** Only the local GUI invokes Google Cloud APIs, using the user's own Desktop OAuth 2.0 client [@Hardt2012] with Proof Key for Code Exchange (PKCE) [@Sakimura2015] and an ephemeral loopback callback listener. Explicit diagnostics detect misconfigured web-client JSON files, expired Testing-mode refresh tokens, and unlinked wearable accounts (`FAILED_PRECONDITION`).
2. **SQLite Local Ledger & Integrity Rules (`lab.py`):** Data are ingested in 13-day transactional chunks with rollback protection against partial re-reads that would drop previously captured sleep rows. Automated pre-migration backups preserve existing archives when upgrading from predecessor importers. Three domain invariants are enforced at storage and query time:
   - **Provenance separation:** `google-wearables` streams remain distinct from `all-sources` aggregates.
   - **Honest missingness (`NULL ≠ 0`):** Unobserved hours remain SQL `NULL`; daytime aggregates require ≥14 observed hours (`step_hours >= 14`, `hr_hours >= 14`) before entering correlation analyses.
   - **DST-safe temporal alignment:** Each local activity day ($D$, 06:00–20:00; evening 17:00–20:00) is deterministically paired with the single `mainSleep` session ending on wake date $D+1$ (before 15:00 local time), while overlapping workout intervals are merged via interval union to prevent double counting.
3. **Read-Only MCP Boundary (`ias_mcp.py`):** Built on FastMCP over `stdio` (zero network listener, zero Google API credentials), the MCP server opens SQLite with `?mode=ro` URI semantics and `PRAGMA query_only=ON`. Tool annotations (`readOnlyHint=True`) complement rather than replace database-level enforcement, and free-text journal notes are stripped before returning JSON payloads.
4. **Deterministic Synthetic Bench Fixture (`seed=815`):** A built-in 60-day synthetic dataset with deliberate missing-hour gaps provides an offline positive control for regression testing (`test_ias.py`, `test_lab.py`, `verify.py`) and cross-platform packaging verification without touching personal records.

# Empirical Validation

To validate the workflow beyond synthetic fixtures—where daytime steps strongly predict awake minutes ($\rho = -0.876$, $n = 56$)—`IAS Sleep Lab` was deployed on a full 366-day personal wearable archive (de-identified to relative Day 1–366 and `Case Night #1–#5` under `research/ias-sleep-lab-n1/` in the Project ATLAS repository). Across $n = 351$ eligible nights (6 missing, 7 multiple main records, 2 outside the night window), raw daytime steps exhibited no meaningful association with subsequent wakefulness ($\rho = -0.007$, $p = 0.90$), illustrating how real-world longitudinal data diverge sharply from synthetic expectations. Crucially, the read-only MCP audit coupled with formal non-parametric change-point testing [@Pettitt1979], circular block-bootstrap confidence intervals [@Politis1994], and hourly physiological inspection uncovered a statistically robust mid-year regime shift in sleep fragmentation, flagged a sparse-predictor mirage (`late_exercise`, only 4/351 non-zero days), and distinguished quiet-wake/stitching anomalies from late-evening autonomic arousal. Consistent with wearable validation literature [@Chinoy2021; @Menghini2021], outputs are explicitly framed as exploratory wearable phenotypes rather than polysomnographic diagnoses, and the package includes a CENT-2015 [@Shamseer2015] prospective N-of-1 trial template to support future controlled interventions such as time-in-bed consolidation [@Spielman1987].

# Availability and Reuse

`IAS Sleep Lab` source code is released under the MIT License; documentation, PDFs, figures, and the accompanying de-identified 366-day dataset are released under CC-BY-4.0. Source code, tests, release binaries, FAIR4RS metadata (`CITATION.cff`, `codemeta.json`, `.zenodo.json`), and the full reproducibility capsule are archived at <https://github.com/RandoSY/project-atlas> and documented interactively at <https://randosy.github.io/project-atlas/atlas/ias/sleep-lab/>.

# Acknowledgements & AI Assistance Disclosure

This software is part of Project ATLAS, an open-inquiry intellectual estate focused on measurement discipline and reproducible tools. Development, documentation structuring, and narrative drafting were assisted by large language models under continuous human direction and review; all statistical computations, unit tests, schema invariants, and reproducibility checks were executed deterministically by local Python and SQLite code. The author assumes full responsibility for the software, claims, and accuracy of this manuscript.

# References
