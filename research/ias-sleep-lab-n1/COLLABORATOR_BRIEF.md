# Collaborator Brief — IAS Sleep Lab & 366-Day N-of-1 Wearable Sleep Audit

**Author:** Rando Young · ORCID: [0009-0003-1657-0243](https://orcid.org/0009-0003-1657-0243) · Independent Researcher, Project ATLAS  
**Live Exhibit:** <https://randosy.github.io/project-atlas/atlas/ias/sleep-lab/>  
**Repository:** <https://github.com/RandoSY/project-atlas> (MIT code · CC-BY-4.0 data/docs)

---

## Why This Work Matters (60-Second Summary)

Consumer wearables promise longitudinal sleep insight, yet real-world analyses routinely suffer from five silent methodological failures: (1) mixing phone and watch data streams, (2) treating missing wear hours as zero activity, (3) DST/midnight day-to-night misalignment, (4) naive i.i.d. correlation tests ignoring serial autocorrelation and sparse predictors, and (5) opaque copy-paste "AI health chat" workflows.

**IAS Sleep Lab 1.2.0** addresses all five in one portable, local-first program (`gui`, `cli`, and SQLite-enforced read-only `mcp`). Stress-testing the instrument on a **de-identified 366-day N-of-1 wearable archive** (`n = 351` eligible nights) revealed:

- **Synthetic vs. real contrast:** In the offline positive-control fixture (`seed=815`), daytime steps predict wakefulness (`ρ = −0.876`). On real longitudinal data, raw daytime steps were completely flat (`ρ = −0.007`).
- **Sparse-predictor mirage caught:** Naive ranking flagged `late_exercise → awake` despite only **4/351** non-zero days — a classic trap exposed by reporting `n_nonzero`, Bonferroni, BH-FDR, and 7-day circular block-bootstrap CIs.
- **Data-driven regime shift:** Non-parametric Pettitt and CUSUM block-permutation tests identified a dramatic mid-year structural shift in reported awake time and sleep efficiency — accompanied by a ~1.7 h delay in median wake time.
- **Two-mode extreme WASO autopsy:** Hourly heart-rate and step profiles separated the worst five nights into quiet-wake / possible wearable-stitching episodes (**Mode A**) vs. late-evening autonomic arousal (**Mode B**).

## What Is Already Built & Verified

1. **Open-source software + portable binaries** (Windows x64 & Pi OS arm64) with unit tests (`test_ias.py`, `test_lab.py`, `verify.py`) and FAIR4RS metadata (`CITATION.cff`, `codemeta.json`, `.zenodo.json`).
2. **Track 1 JOSS paper draft** (`software/ias-sleep-lab/paper/paper.md` + `paper.bib`).
3. **Track 2 IMRaD preprint** (`research/ias-sleep-lab-n1/manuscript/`) + Pandoc `.docx`/`.tex` exports + fully deterministic `reproduce_paper.py` capsule (`SHA-256` verified).
4. **CENT-2015 Phase 2 protocol** (`PROTOCOL_PHASE2_CENT2015.md`) for an optional prospective A–B–A time-in-bed consolidation trial.

## Where Academic / Clinical Collaborators Can Add High Value

1. **Clinical Sleep Medicine / Chronobiology Co-Authorship:** Reviewing behavioral framing (Spielman sleep restriction / stimulus control), PSG cross-validation caveats, and target venue strategy (*SLEEP Advances*, *JMIR Formative Research*, or *JCSM* technical brief).
2. **Multi-Participant Pilot Validation:** Deploying `IAS Sleep Lab` across 10–30 consented participants (with IRB approval) to test generalizability of the provenance/MCP audit architecture and compare wearable Mode A episodes against home sleep apnea testing or Actiwatch/PSG reference nights.
3. **Biomedical Informatics & LLM-Safety Benchmarking:** Extending the read-only `ias_mcp.py` contract into a formal benchmark evaluating how structured, `NULL`-honest MCP tools reduce hallucinations versus raw CSV prompting.

## Contact & Reuse

All public artifacts are strictly de-identified (zero calendar dates, notes, tokens, or PII). Interested collaborators are invited to open a GitHub Discussion/Issue at <https://github.com/RandoSY/project-atlas/issues> (prefix `[Sleep Lab Collaboration]`).
