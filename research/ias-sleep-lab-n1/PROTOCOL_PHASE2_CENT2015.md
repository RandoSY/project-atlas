# Phase 2 OSF Pre-Registration Protocol (CENT 2015 Aligned)

**Working Title:** *Time-in-Bed Consolidation and Fixed Wake-Anchor Scheduling in Chronic Fragmented Sleep: A Prospective 6-Week A–B–A N-of-1 Wearable Trial*  
**Protocol Author:** Rando Young (ORCID: [0009-0003-1657-0243](https://orcid.org/0009-0003-1657-0243)) · Independent Researcher, Project ATLAS  
**Reporting Guideline:** CONSORT Extension for N-of-1 Trials (**CENT 2015**; Shamseer et al., *BMJ* 2015)  
**Instrument:** IAS Sleep Lab 1.2.0-preview (local SQLite + read-only MCP audit)

> **Purpose of this file:** Ready-to-paste Open Science Framework (OSF) pre-registration template. Register **before** collecting Phase 2 intervention data so prospective findings carry full confirmatory credibility rather than retrospective hypothesis-generation status.

## 1. Study Design (A–B–A Withdrawal / Reversal, 42 Nights)

| Phase | Duration | Protocol |
| :--- | :--- | :--- |
| **A1 (Baseline)** | 14 consecutive nights | Habitual sleep/wake schedule; continue normal wearable capture + daily 1-tap `Experiment` journal entries (`caffeine`, `nap`, `rested` 1–5). |
| **B (Intervention)** | 14 consecutive nights | Fixed wake-anchor (consistent ±15 min daily wake time), **time-in-bed (TIB) ceiling** capped at baseline median `asleep_min + 30 min` (minimum safe floor: 5.5–6.0 h per clinical guidance — consult a clinician if daytime sleepiness increases!), no lying awake in bed >20 min (stimulus control), and 1-hour pre-bed wind-down log. |
| **A2 (Return / Follow-Up)** | 14 consecutive nights | Lift strict ceiling while maintaining optional wake anchor to test persistence vs. reversal of efficiency gains. |

*Clinical safety note:* Time-in-bed restriction increases temporary daytime sleepiness and is **not** recommended without medical supervision if the participant drives heavy machinery, has bipolar disorder, epilepsy, untreated sleep apnea, or severe cardiovascular instability.

## 2. Primary & Secondary Hypotheses (Pre-Specified)

- **H1 (Primary — Efficiency):** Median wearable `efficiency_pct` during Phase **B** will exceed Phase **A1** by ≥5 percentage points (one-sided block-permutation test, $\alpha = 0.05$, `block_len = 3` or `7`).
- **H2 (Primary — Fragmentation):** Median `awake_min` during Phase **B** will decrease by ≥25 minutes relative to Phase **A1**.
- **H3 (Secondary — Bedtime Regularity):** Median night-to-night `|Δbedtime|` will decrease by ≥30 minutes during Phase **B**.
- **H4 (Secondary — Subjective Restedness):** Daily 1–5 `rested` journal ratings (excluded from public release or aggregated only) will show no worsening during Phase **B** compared to **A1**.

## 3. Data Provenance, Missingness & Exclusion Rules

- Pre-specified rules locked to IAS Sleep Lab v1.2.0 (`lab.py`):
  - Single `mainSleep` record (`sleep_status == "ok"`).
  - Unobserved hours preserved as `NULL` (never zero-imputed).
  - Missing nights are logged explicitly and excluded rather than interpolated.
- **No mid-trial peeking:** Analysis script runs only after Day 42 closes (or at pre-specified safety check only for severe sleepiness).

## 4. Analysis Plan (Deterministic Capsule)

- Reuse `research/ias-sleep-lab-n1/scripts/reproduce_paper.py` extended with Phase A1 vs. B vs. A2 comparison metrics, Hodges-Lehmann median shift with 95% block-bootstrap CI, and lag-1 autocorrelation check.
- Report **both** positive and null findings transparently, plus any protocol deviations (travel, illness, device charging gaps).

## 5. Ethics & Informed Self-Consent

Single-subject autobiographical protocol (`N = 1`) conducted by the investigator on personal wearable data with no external human participants. If pursued as part of a formal academic collaboration or clinical journal submission, seek institutional IRB **"Not Human Subjects Research" (NHSR)** determination prior to data collection.
