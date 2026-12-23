---
title: "Beyond Step Count: A Local-First, Read-Only MCP Architecture for Reproducible Longitudinal Wearable Sleep Analytics and a 366-Day N-of-1 Methodological Audit"
author:
  - name: "Rando Young"
    affiliation: "Independent Researcher, Project ATLAS, USA"
    orcid: "0009-0003-1657-0243"
date: "December 23, 2026"
bibliography: references.bib
---

**Preprint v1.0 · December 23, 2026**  
**Author:** Rando Young (ORCID: [0009-0003-1657-0243](https://orcid.org/0009-0003-1657-0243))  
**Affiliation:** Independent Researcher, Project ATLAS, USA  
**Target Venues:** *SLEEP Advances* (Oxford University Press) · *JMIR Formative Research*  
**Code & Data Availability:** MIT (software) / CC-BY-4.0 (data, figures, manuscript) — <https://github.com/RandoSY/project-atlas>  
**Interactive Exhibit:** <https://randosy.github.io/project-atlas/atlas/ias/sleep-lab/>

---

## Structured Abstract

**Background:** Consumer wrist wearables provide continuous, multi-year longitudinal records of sleep and physical activity, yet informal analyses routinely suffer from data-provenance mixing, zero-imputation of missing wear hours, daylight saving time (DST) misalignment, ignored serial autocorrelation, and opaque copy-paste prompting of large language models (LLMs).

**Objective:** To present `IAS Sleep Lab 1.2.0`—a local-first, three-interface (`gui`, `cli`, and SQLite-enforced read-only Model Context Protocol [`mcp`]) wearable sleep-analytics system—and demonstrate its methodological value through a fully reproducible, de-identified 366-day N-of-1 longitudinal audit.

**Methods:** Hourly wearable step counts, heart rate, `mainSleep` sessions, and logged exercise intervals were ingested via OAuth 2.0 + PKCE from the Google Health API v4 into a local SQLite ledger enforcing `NULL ≠ 0` missing-hour semantics, provenance separation (`google-wearables` vs. `all-sources`), and DST-safe day-to-night pairing (`D → D+1`). De-identified records (`day_index` 1–366; relative clock hours; zero calendar dates, free-text notes, or personal identifiers) were audited via a deterministic NumPy/Pandas capsule (`seed=2026`, `B=5,000`) incorporating Pettitt non-parametric change-point detection, CUSUM block-permutation testing, calendar-aligned lag 1–7 autocorrelation, circular block-bootstrap 95% confidence intervals (`block_len = 7` days), Bonferroni and Benjamini-Hochberg false discovery rate (FDR) correction, and hourly physiological inspection of extreme wake-duration nights.

**Results:** Of 366 consecutive days, 351 met single-session eligibility criteria (6 missing, 7 multiple main records, 2 outside the night window; 332 days with >=14 observed daytime hours). Whereas the built-in synthetic positive-control fixture produced a strong negative association (`ρ = −0.876`, `n = 56`), real daytime step count showed no relationship with subsequent wakefulness (`ρ = −0.007`, 7-day block-bootstrap 95% CI `[−0.131, +0.115]`, block-permutation `p = 0.9168`, `n = 324`). Zero of 15 daytime activity–sleep pairs survived Bonferroni (`α = 0.0033`) or BH-FDR correction (`q >= 0.1140`). Sparse-predictor screening flagged nominal associations for `late_exercise_min` (`bouts`: `ρ = −0.132`, block-perm `p = 0.0076`) as statistical mirages driven by only **4/351** non-zero days. Formal change-point testing revealed a significant structural deterioration in reported awake time and sleep efficiency at **Day 180** (Pettitt `K_T = 11,619`, `p = 1.5e-08`; efficiency `K_T = 12,051`, `p = 3.8e-09`; both CUSUM block-perm `p = 0.0002`), **preceding** a ~1.7-hour phase delay in bedtime (Day 236, `p = 2.0e-10`) and wake time (Day 233, `p = 2.8e-12`) by ~53 days. Post-shift median awake time rose from 69.0 to 128.0 min (`p = 9.7e-10`), efficiency fell from 83.7% to 72.9% (`p = 2.3e-10`), and nights below 75% efficiency tripled (17.1% to 54.7%). Lag-1 autocorrelation was positive for `awake_min` (`r = +0.246`) and negative for `asleep_min` (`r = −0.123`), with weekly periodicity at lag 7 (`r = +0.172` to `+0.187`). Timing and consolidation metrics dominated effect sizes (`tib_min → awake_min`: `ρ = +0.638`, 95% CI `[+0.576, +0.697]`; `wake_hr_rel → awake_min`: `ρ = +0.364`, `[+0.264, +0.454]`; `bed_hr_rel → asleep_min`: `ρ = −0.302`, `[−0.389, −0.210]`; `prev_awake_min → awake_min`: `ρ = +0.257`, `[+0.140, +0.360]`). Hourly autopsies separated the five highest-WASO nights (362–455 min awake) into quiet-wake / potential wearable-stitching episodes (**Mode A**, `n = 2`) versus late-evening autonomic arousal (**Mode B**, `n = 3`, pre-midnight peak 74.4–77.2 bpm).

**Conclusions:** Structured, read-only MCP access over a provenance-enforcing local SQLite archive enables reproducible, autocorrelation-robust wearable sleep science while preventing naive activity-correlation myths, sparse-data artifacts, and ungrounded LLM speculation. Although consumer wrist-PPG metrics are not clinical polysomnography equivalents and `N = 1` findings cannot generalize, this architecture provides a reusable FAIR4RS blueprint for transparent longitudinal informatics and prospective CENT-2015 N-of-1 trials.

**Keywords:** consumer wearables; longitudinal sleep analytics; Model Context Protocol (MCP); N-of-1; change-point detection; circular block bootstrap; SQLite; FAIR4RS; reproducible research.

---

## 1. Introduction

Consumer wrist-worn photoplethysmography (PPG) and accelerometry devices now generate multi-year, high-frequency longitudinal records of sleep duration, fragmentation, heart rate, and ambulatory activity. Validation studies against gold-standard polysomnography (PSG) demonstrate that modern consumer trackers estimate gross sleep–wake timing reasonably well while exhibiting systematic biases in wake-after-sleep-onset (WASO) classification and quiet wakefulness [@Chinoy2021; @Menghini2021]. Consequently, consumer wearables are most scientifically valuable as **within-person longitudinal measurement instruments**—provided that ingestion, cleaning, statistical inference, and narrative synthesis meet rigorous methodological standards.

In practice, however, independent researchers, clinicians, and citizen scientists exploring personal wearable archives frequently encounter five recurring failure modes:

1. **Stream conflation:** Blending phone-derived and wearable-derived totals into a single undifferentiated daily sum.
2. **Silent zero-imputation:** Treating missing or un-worn hours as zero steps or zero heart-rate activity rather than unknown (`NULL`).
3. **Temporal misalignment:** Pairing midnight-crossing sleep episodes with the wrong preceding activity day or introducing off-by-one-hour errors across daylight saving time (DST) boundaries.
4. **Statistical fragility under serial dependence:** Applying naive independent-and-identically-distributed (i.i.d.) correlation tests to autocorrelated time series, ignoring multiplicity across dozens of predictor–outcome pairs, and celebrating nominal *p*-values driven by sparse binary/rare predictors.
5. **Opaque AI-assisted analysis:** Copy-pasting partial summaries into conversational LLMs without read-only database enforcement, provenance guarantees, or deterministic reproduction scripts.

Mature open-source actigraphy libraries such as `GGIR` [@Migueles2019] and `pyActigraphy` [@Hammad2021] address raw accelerometry file processing thoroughly, yet do not target modern OAuth 2.0 cloud health API ingestion or expose structured, database-enforced read-only tool interfaces for LLM auditing. This paper introduces **IAS Sleep Lab 1.2.0**—a FAIR4RS-aligned [@Barker2022] local-first software instrument implementing a **one program, three interfaces** architecture (`gui`, `cli`, and `mcp`)—and reports a complete, de-identified 366-day N-of-1 methodological audit illustrating how disciplined software design and autocorrelation-robust statistics uncover patterns invisible to simple step-count correlations.

---

## 2. Methods

### 2.1 System Architecture, OAuth 2.0 + PKCE Ingestion, and Read-Only MCP Boundary

`IAS Sleep Lab 1.2.0` is implemented in Python and packaged as standalone single-executable builds for Windows x64 and 64-bit Raspberry Pi OS (ARM64). All analytical logic lives in one shared engine (`lab.py`) backed by a single local SQLite 3 database (`archive/ias.sqlite3`), accessed through three strictly scoped interfaces:

- **Graphical Dashboard (`gui`):** Invokes the Google Health API v4 using a user-supplied Desktop OAuth 2.0 client [@Hardt2012] with Proof Key for Code Exchange (PKCE) [@Sakimura2015] over an ephemeral loopback listener. Explicit diagnostics identify misconfigured web-client credentials, expired Testing-mode refresh tokens, and unlinked wearable accounts.
- **Command-Line Interface (`cli`):** Emits deterministic JSON summaries and runs offline regression tests (`test_ias.py`, `test_lab.py`, `verify.py`) against a built-in 60-day synthetic benchmark fixture (`seed = 815`) with intentional missing-hour gaps.
- **Read-Only Model Context Protocol Server (`mcp`):** Built on FastMCP over `stdio` (zero network listener, zero cloud API access, zero OAuth credentials). Enforcement occurs at the **storage engine layer** via SQLite URI `?mode=ro` plus `PRAGMA query_only=ON`, not merely through advisory MCP tool annotations (`readOnlyHint=True`). Free-text journal notes are stripped before returning payloads to any connected LLM client. Three tools are exposed: `daily_summary`, `hourly_activity`, and `sleep_association`.

Data ingestion processes 13-day transactional chunks with rollback protection against partial re-reads that would overwrite existing sleep records, plus automated pre-migration backups when upgrading from predecessor importers. Three domain invariants govern storage and analysis:

1. **Provenance separation:** `google-wearables` hourly streams remain distinct from `all-sources` aggregates.
2. **Honest missingness (`NULL ≠ 0`):** Unobserved hours remain SQL `NULL`; daytime step and heart-rate aggregates enter correlation analyses only when all 14 hours of the local daytime window (06:00–20:00) are observed (`step_hours >= 14`, `hr_hours >= 14`). Evening step totals (17:00–20:00) require all 3 evening hours.
3. **DST-safe temporal alignment & interval unions:** Each local activity day $D$ (06:00–20:00; evening 17:00–20:00) is paired deterministically with the single `mainSleep` session ending on wake date $D+1$ prior to 15:00 local time and starting at or after 20:00 on day $D$. Overlapping logged exercise sessions are merged via sorted interval union to prevent double counting.

### 2.2 N-of-1 Cohort, Eligibility Criteria, and De-Identification Protocol

The empirical demonstration audits 366 consecutive local calendar days of single-subject (`N = 1`) personal wearable data archived locally using `IAS Sleep Lab 1.2.0`. Prior to statistical capsule execution and public release, all records were deterministically de-identified:

- Exact calendar dates (`YYYY-MM-DD`), wake dates, weekday labels, and month/holiday indicators were removed and replaced by sequential `day_index` (`1..366`).
- Sleep onset and end timestamps were converted to decimal hours relative to wake-date local midnight (`bed_hr_rel`, `wake_hr_rel`; e.g., 23:30 = `−0.50`, 01:15 = `+1.25`).
- The five nights with the highest reported `awake_min` were anonymized as `Case Night #1` through `Case Night #5`, with hourly step and heart-rate profiles indexed strictly by `rel_hour` (`−7` = 17:00 prior evening through `+14` = 14:00 wake afternoon).
- All free-text journal entries, device identifiers, email addresses, and credential paths were excluded.

The resulting public files (`research/ias-sleep-lab-n1/data/n1_366day_deidentified.csv` and `case_nights_hourly_deidentified.csv`) plus their variable schema (`DATA_DICTIONARY.md`) serve as the sole input to the reproduction script.

### 2.3 Statistical Analysis Plan

All inferential statistics were computed deterministically in `scripts/reproduce_paper.py` using pure NumPy, Pandas, and Matplotlib (`SEED = 2026`, zero external statistical packages, byte-identical JSON output across repeated runs verified via `SHA-256`).

- **Descriptives & Regime Comparison:** Medians, interquartile ranges (IQR), means, and clinically meaningful threshold shares (`asleep < 6 h`, `≥ 7 h`, `awake ≥ 120 min`, `≥ 180 min`, `efficiency < 75%`, `≥ 85%`, `TIB ≥ 9 h`) were computed across all eligible nights and compared across data-driven regimes via two-sided tie-corrected Mann-Whitney $U$ tests.
- **Formal Non-Parametric Change-Point Detection:** To avoid arbitrary visual midpoint splitting, single structural breaks were tested across `awake_min`, `efficiency_pct`, `wake_hr_rel`, `bed_hr_rel`, and `asleep_min` using the exact Pettitt rank test [@Pettitt1979]:
  $$U_{t,T} = \sum_{i=1}^{t}\sum_{j=t+1}^{T} \operatorname{sgn}(x_i - x_j), \qquad K_T = \max_{1 \le t < T} |U_{t,T}|, \qquad p \approx 2\exp\!\left(\frac{-6K_T^2}{T^3 + T^2}\right).$$
  Because Pettitt's asymptotic *p*-value assumes independence, each series was cross-checked with a standardized cumulative-sum statistic $M = \max_t |\sum_{i=1}^t z_i / \sqrt{T}|$ calibrated against `B = 5,000` **block-permuted** surrogates (contiguous 7-day blocks shuffled at random) that preserve within-week serial correlation.
- **Calendar-Aligned Autocorrelation:** Lag-1 through lag-7 Pearson autocorrelation functions (ACF) were computed strictly over pairs separated by exact calendar `day_index` lags of $k$ days.
- **Autocorrelation-Robust Association Testing & Multiplicity Control:** For all 15 daytime activity–sleep pairs (`steps_day`, `steps_evening`, `exercise_min`, `late_exercise_min`, `day_bpm` × `awake_min`, `bouts`, `asleep_min`) and 8 timing/time-in-bed/persistence pairs, we computed Spearman's rank correlation $\rho$ (average-tie ranks), exact Student-*t* naive two-tailed *p*-values (via continued-fraction regularized incomplete beta), **7-day circular moving-block bootstrap** 95% confidence intervals (`B = 5,000`, inspired by @Politis1994), and **7-day block-permutation** two-tailed *p*-values. Family-wise error was controlled with Bonferroni ($\alpha = 0.05/15 = 0.00333$ for activity pairs) and Benjamini-Hochberg FDR $q$-values [@Benjamini1995]. Every predictor reports its effective non-zero sample size (`n_nonzero`) to expose sparse-data artifacts.
- **Two-Mode Extreme-WASO Autopsy:** Hourly mean heart rate (`bpm`) and step counts across `rel_hour` `−5..−1` (late evening) and `+1..+7` (overnight) were compared across `Case Night #1–#5` to distinguish low-arousal quiet wakefulness / potential session-stitching episodes (**Mode A**) from sustained late-evening sympathetic/behavioral arousal (**Mode B**).

### 2.4 Ethics, Self-Experimentation, and AI/MCP Provenance Statement

This retrospective study analyzes strictly single-subject, author-owned, non-interventional wearable data collected by the investigator during routine personal monitoring; no other human participants, minors, patients, or external records are involved, and no experimental clinical intervention was administered. It is therefore outside the scope of human-subjects trials under standard self-experimentation exemptions and carries zero medical-device or diagnostic claims. If extended to multi-participant deployment or submitted to venues requesting formal institutional confirmation, an IRB "Not Human Subjects Research" (NHSR) determination will be obtained prior to additional data collection.

In accordance with emerging AI-reporting standards [@Collins2024], we explicitly separate **deterministic analytical computation** from **AI-assisted synthesis**: every numeric value, rank correlation, bootstrap interval, change-point statistic, ACF estimate, and figure in this manuscript was generated exclusively by local, deterministic Python and SQLite execution (`reproduce_paper.py`, verified `SHA-256` deterministic across repeated runs). Connected LLM tooling interacted solely via the read-only `ias-live` MCP interface to assist hypothesis structuring, literature cross-checking, and narrative drafting under continuous human oversight and verification.

---

## 3. Results

### 3.1 Data Completeness and Cohort Overview

Across 366 consecutive local activity days, **351 nights (95.9%)** met single-session eligibility criteria (`sleep_status == "ok"`). Fifteen days were excluded transparently without interpolation: 7 had multiple `mainSleep` records, 6 had missing sleep sessions, and 2 fell outside the pre-specified night window. Full 14-hour daytime wear coverage was achieved on **332/366 days (90.7%)** for both wearable steps and heart rate.

Across all 351 eligible nights, median reported sleep duration was **337.0 min** (IQR 287.0–406.5; mean 347.8 min), with **57.8%** of nights below 6 hours and only **21.7%** reaching >=7 hours. Median reported awake duration was **85.0 min** (IQR 50.0–148.5; mean 108.6 min), with **35.6%** of nights >=120 min awake and **16.5%** >=180 min awake. Median time-in-bed proxy (`tib_min`) was **455.0 min**, median wearable efficiency was **81.0%** (IQR 69.7–87.9%), and median wake bouts were **4.0**. Median local bedtime was **00:50**, wake time **08:56**, and night-to-night absolute bedtime shift (`|Δbedtime|`) **1.52 h**.

### 3.2 Null Daytime Activity Signal vs. Sparse-Predictor Mirage

In the built-in offline synthetic bench fixture (`seed = 815`), daytime steps strongly predict reduced wakefulness (`ρ = −0.876`, `n = 56`), confirming end-to-end pipeline sensitivity. On the real 366-day archive, however, **zero of 15** daytime activity–sleep pairs reached Bonferroni (`α = 0.0033`) or BH-FDR (`q < 0.05`) significance under either naive or 7-day block-permutation inference (Table 2). Critically, daytime step volume (`steps_day → awake_min`) was indistinguishable from zero (`ρ = −0.007`, 95% block CI `[−0.131, +0.115]`, block-perm `p = 0.9168`, `n = 324`).

Automated sparse-predictor auditing flagged the two lowest nominal *p*-values—`late_exercise_min → bouts` (`ρ = −0.132`, naive `p = 0.0134`, block-perm `p = 0.0076`, FDR `q = 0.1140`) and `late_exercise_min → asleep_min` (`ρ = −0.110`, naive `p = 0.0394`, block-perm `p = 0.0202`, FDR `q = 0.1515`)—as **severe sparsity artifacts** driven by only **4/351** non-zero days.

| Predictor (`X`) | Outcome (`Y`) | `n` | `n_nonzero` | Spearman `ρ` | 95% Block CI | Naive `p` | Block-Perm `p` | FDR `q` (block) | Bonf? |
| :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: |
| `late_exercise_min`* | `bouts` | 350 | 4 | −0.132 | [−0.200, −0.054] | 0.0134 | 0.0076 | 0.1140 | no |
| `late_exercise_min`* | `asleep_min` | 351 | 4 | −0.110 | [−0.166, −0.045] | 0.0394 | 0.0202 | 0.1515 | no |
| `day_bpm` | `asleep_min` | 324 | 324 | +0.099 | [+0.007, +0.195] | 0.0754 | 0.0748 | 0.3022 | no |
| `steps_evening` | `awake_min` | 333 | 331 | +0.097 | [−0.029, +0.221] | 0.0778 | 0.0806 | 0.3022 | no |
| `late_exercise_min`* | `awake_min` | 351 | 4 | −0.071 | [−0.179, +0.079] | 0.1841 | 0.2064 | 0.6191 | no |
| `steps_day` | `bouts` | 323 | 323 | −0.050 | [−0.157, +0.053] | 0.3712 | 0.3951 | 0.7948 | no |
| `steps_evening` | `bouts` | 332 | 330 | +0.043 | [−0.085, +0.168] | 0.4386 | 0.4499 | 0.7948 | no |
| `day_bpm` | `awake_min` | 324 | 324 | −0.042 | [−0.180, +0.099] | 0.4493 | 0.5045 | 0.7948 | no |
| `exercise_min` | `awake_min` | 351 | 36 | −0.035 | [−0.126, +0.057] | 0.5121 | 0.5285 | 0.7948 | no |
| `steps_evening` | `asleep_min` | 333 | 331 | +0.032 | [−0.074, +0.137] | 0.5597 | 0.5589 | 0.7948 | no |
| `steps_day` | `asleep_min` | 324 | 324 | +0.030 | [−0.070, +0.134] | 0.5919 | 0.5829 | 0.7948 | no |
| `day_bpm` | `bouts` | 323 | 323 | −0.024 | [−0.141, +0.091] | 0.6736 | 0.6853 | 0.8566 | no |
| `exercise_min` | `asleep_min` | 351 | 36 | −0.014 | [−0.116, +0.090] | 0.7892 | 0.7860 | 0.9070 | no |
| `exercise_min` | `bouts` | 350 | 36 | −0.010 | [−0.109, +0.089] | 0.8563 | 0.8584 | 0.9168 | no |
| `steps_day` | `awake_min` | 324 | 324 | −0.007 | [−0.131, +0.115] | 0.9062 | 0.9168 | 0.9168 | no |

*\*Sparse-predictor mirage: only 4 of 351 eligible nights had non-zero `late_exercise_min`.*

### 3.3 Data-Driven Regime Shift Discovery: Fragmentation Preceded Phase Delay

Exact Pettitt change-point testing uncovered a striking **two-stage temporal sequence** across the year (Figure 1, Figure 2, Table 1):

- **Stage 1 — Consolidation Collapse (Day 180):** Both `awake_min` (`K_T = 11,619`, Pettitt `p = 1.5e-08`, CUSUM max `= 3.252`, block-perm `p = 0.0002`) and `efficiency_pct` (`K_T = 12,051`, `p = 3.8e-09`, CUSUM max `= 3.527`, block-perm `p = 0.0002`) broke sharply at the **exact same day (`Day 180`)**.
- **Stage 2 — Circadian Phase Delay & Duration Drop (~53 Days Later):** `asleep_min` broke downward at **Day 231** (`K_T = 6,675`, `p = 0.0042`, CUSUM block-perm `p = 0.0024`), `wake_hr_rel` shifted later at **Day 233** (`K_T = 14,045`, `p = 2.8e-12`, CUSUM block-perm `p = 0.0002`), and `bed_hr_rel` shifted later at **Day 236** (`K_T = 12,902`, `p = 2.0e-10`, CUSUM block-perm `p = 0.0002`).

| Metric | Overall (`n=351`) | Regime 1 (Days 1–179, `n=170`) | Regime 2 (Days 180–366, `n=181`) | MW-U `p` |
| :--- | ---: | ---: | ---: | ---: |
| Asleep median (min) [IQR] | 337.0 [287–407] | 355.5 [293–425] | 330.0 [280–389] | 0.0194 |
| Awake median (min) [IQR] | 85.0 [50–149] | 69.0 [43–96] | 128.0 [64–186] | 9.7e-10 |
| Efficiency median (%) [IQR] | 81.0 [69.7–87.9] | 83.7 [78.5–88.9] | 72.9 [62.2–85.6] | 2.3e-10 |
| TIB proxy median (min) | 455.0 | 425.5 | 468.0 | 0.0091 |
| Bedtime median (local) | 00:50 | 00:26 | 01:13 | 5.4e-06 |
| Wake time median (local) | 08:56 | 07:59 | 09:41 | 4.0e-12 |
| Nights <75% efficiency (%) | 36.5% | 17.1% | 54.7% | — |
| Nights >=120 min awake (%) | 35.6% | 17.6% | 52.5% | — |

Splitting at the data-driven Day 180 break shows **median awake duration nearly doubled (+59.0 min)**, **efficiency fell −10.8 percentage points**, **nights with >=120 min awake tripled (17.6% → 52.5%)**, and **median wake time shifted +1 h 42 min later (07:59 → 09:41)**.

### 3.4 Timing, Time-in-Bed Consolidation, and Autocorrelation Structure

Calendar-aligned lag 1–7 ACF analysis confirmed substantial non-independence, justifying our 7-day circular block-bootstrap design: `awake_min` exhibited lag-1 persistence (`r = +0.246`, `n = 350`) and lag-7 weekly periodicity (`r = +0.172`, `n = 344`); `efficiency_pct` similarly showed lag-1 `r = +0.255` and lag-7 `r = +0.187`. By contrast, `asleep_min` displayed a **negative lag-1 correlation (`r = −0.123`)** consistent with homeostatic sleep rebound after short nights alongside positive weekly periodicity at lag 7 (`r = +0.180`).

Unlike daytime step volume, **7 of 8** timing, time-in-bed, and night-to-night persistence relationships survived Bonferroni correction under 7-day block-permutation testing (`p = 0.0002`, minimum resolution at `B = 5,000`; Table 3, Figure 3A). Note the structural mathematical coupling inherent to `tib_min = asleep_min + awake_min`, which we report transparently alongside independent clock-time (`wake_hr_rel`, `bed_hr_rel`) and lagged (`prev_awake_min`) associations.

| Relationship | `n` | Spearman `ρ` | 95% Block CI | Naive `p` | Block-Perm `p` | Bonf? |
| :--- | ---: | ---: | :---: | ---: | ---: | :---: |
| Time in bed → Awake | 351 | +0.638 | [+0.576, +0.697] | 2.0e-41 | 0.0002 | YES |
| Wake time → Awake | 351 | +0.364 | [+0.264, +0.454] | 2.0e-12 | 0.0002 | YES |
| Bedtime → Asleep | 351 | −0.302 | [−0.389, −0.210] | 7.7e-09 | 0.0002 | YES |
| Prior-night awake → Awake | 340 | +0.257 | [+0.140, +0.360] | 1.6e-06 | 0.0002 | YES |
| Bedtime shift → Awake | 340 | −0.102 | [−0.238, +0.033] | 0.0594 | 0.0832 | no |
| Bedtime → Awake | 351 | −0.234 | [−0.341, −0.133] | 9.5e-06 | 0.0002 | YES |
| Wake time → Asleep | 351 | +0.319 | [+0.214, +0.427] | 1.0e-09 | 0.0002 | YES |
| Time in bed → Efficiency | 351 | −0.380 | [−0.467, −0.286] | 1.8e-13 | 0.0002 | YES |

### 3.5 Two-Mode Hourly Autopsy of Extreme Wakefulness

De-identified hourly profiles for the five nights with the highest reported `awake_min` (362–455 min; Figure 3B, Table 4) separated cleanly into two distinct wearable phenotypes:

| Case Night | Awake | Asleep | Eff % | Bed–Wake (rel) | Eve Steps (`-5..-1`) | Eve Peak HR | Ovn Min HR | Wearable Phenotype |
| :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |
| Case Night #1 | 455 m | 285 m | 38.5% | 21:32–09:52 | 499 | 73.2 bpm | 55.5 bpm | Mode A (quiet wake / possible stitching) |
| Case Night #2 | 437 m | 261 m | 37.4% | 00:08–11:46 | 633 | 75.1 bpm | 53.9 bpm | Mode B (late-evening arousal) |
| Case Night #3 | 400 m | 161 m | 28.7% | 22:54–08:15 | 649 | 77.2 bpm | 54.4 bpm | Mode B (late-evening arousal) |
| Case Night #4 | 374 m | 395 m | 51.4% | 23:47–12:36 | 1,298 | 74.4 bpm | 54.3 bpm | Mode B (late-evening arousal) |
| Case Night #5 | 362 m | 476 m | 56.8% | 22:51–12:49 | 70 | 67.6 bpm | 57.1 bpm | Mode A (quiet wake / possible stitching) |

In **Mode A** (`Case Night #1` and `#5`), heart rate settled rapidly into resting ranges (55.5–57.1 bpm) with minimal overnight ambulation, raising the testable hypothesis of prolonged quiet wakefulness in bed or multi-segment wearable session stitching. By contrast, **Mode B** (`Case Night #2–#4`) displayed sustained pre-midnight activity (633–1,298 evening steps) and elevated late-evening heart rate peaking at **74.4–77.2 bpm** prior to sleep onset—consistent with delayed circadian wind-down or physiological arousal.

---

## 4. Discussion

Three principal methodological and practical lessons emerge from this 366-day N-of-1 audit.

**First, architectural safeguards prevent silent self-tracking falsehoods.** Had this archive relied on naive step-count correlations or unscreened ranking, a user might have concluded either that "walking more does nothing" without examining timing, or that "late exercise prevents awakenings" based on 4 non-zero days out of 351. Separating `NULL` wear gaps from zero activity, reporting `n_nonzero` alongside FDR/Bonferroni flags, and enforcing `PRAGMA query_only=ON` read-only MCP boundaries directly protect both human analysts and LLM collaborators from over-interpreting artifacts.

**Second, formal change-point detection outperformed visual inspection and revealed a lead–lag hypothesis.** Visual inspection previously placed the mid-year decline near Day 192; exact Pettitt and CUSUM block-permutation testing pinned the consolidation collapse sharply to **Day 180**—53 days *before* median bedtime and wake time delayed by ~1.7 hours (Days 231–236). In behavioral sleep medicine, this temporal signature aligns closely with **Spielman's model of conditioned wakefulness and compensatory sleep extension** [@Spielman1987]: rising fragmentation and lying awake longer in bed (`tib_min` median rising from 425.5 to 468.0 min) frequently precede delayed morning wake anchors and worsening sleep efficiency. Rather than treating prolonged time in bed as restorative, controlled **time-in-bed consolidation and fixed wake-anchor scheduling** represent the primary testable intervention for Phase 2.

**Third, wearable phenotypes require clinical humility.** Wrist PPG/accelerometry trackers cannot diagnose insomnia, sleep apnea, periodic limb movements, or autonomic disorders, and extreme `awake_min` counts may combine genuine cortical arousal with motion-quiet wakefulness or algorithmic stitching errors [@Chinoy2021; @Menghini2021]. The Mode A versus Mode B taxonomy presented here is explicitly hypothesis-generating—intended to guide structured discussion with a sleep clinician and motivate PSG or multi-sensor validation, not to substitute for medical evaluation.

### Limitations

1. **Single-subject observational design (`N = 1`):** Findings describe one individual's longitudinal record and cannot generalize to broader populations or establish causality.
2. **Consumer wearable measurement error:** No concurrent PSG, actiwatch, or home sleep apnea testing ground truth was available.
3. **Unmeasured confounders:** Medication timing, caffeine dose, alcohol, ambient room light/temperature, illness, travel, and psychosocial stressors were not captured prospectively in the historical year.
4. **Structural coupling of `TIB`:** Because `tib_min = asleep_min + awake_min`, correlations between `tib_min` and `awake_min` or `efficiency_pct` combine behavioral opportunity with algebraic sharing; they should be interpreted strictly alongside independent clock-time (`bed_hr_rel`, `wake_hr_rel`) and lagged (`prev_awake_min`) associations.

### Future Work — Prospective CENT-2015 N-of-1 Trial

To move from retrospective observation to causal within-person inference, the repository includes a ready-to-register 6-week A–B–A withdrawal protocol (`PROTOCOL_PHASE2_CENT2015.md`) aligned with the **CENT 2015** CONSORT extension [@Shamseer2015], testing fixed wake-anchor scheduling and gentle time-in-bed consolidation alongside prospective daily `Experiment` journal logging (`caffeine`, `nap`, `rested`). Multi-participant IRB-approved pilots comparing `IAS Sleep Lab` Mode A episodes against clinical sleep testing represent the natural next translational milestone.

---

## 5. Data Availability, Code Availability, and Competing Interests

- **Code Availability (MIT License):** Source code, offline unit tests (`test_ias.py`, `test_lab.py`, `verify.py`), portable executables, JOSS paper (`software/ias-sleep-lab/paper/paper.md`), and FAIR4RS metadata (`CITATION.cff`, `codemeta.json`, `.zenodo.json`) are publicly archived at <https://github.com/RandoSY/project-atlas>.
- **Data Availability (CC-BY-4.0):** The de-identified 366-day daily CSV (`n1_366day_deidentified.csv`), relative hourly case-night CSV (`case_nights_hourly_deidentified.csv`), variable dictionary (`DATA_DICTIONARY.md`), and deterministic reproduction capsule (`scripts/reproduce_paper.py`, `SHA-256` verified JSON output) reside under `research/ias-sleep-lab-n1/` in the same repository. Raw SQLite databases containing calendar dates, free-text notes, and OAuth tokens remain strictly private and local.
- **Persistent Archive / DOI:** Zenodo release tag `ias-sleep-lab-v1.2.0` prepared via `.zenodo.json` *(DOI placeholder pending initial release minting)*.
- **Funding:** None (independent self-funded research).
- **Competing Interests:** The author declares no financial or commercial competing interests.

---

## Appendix A — Reporting Guidelines Checklist (STROBE, FAIR4RS, & AI Provenance)

| Framework | Key Item | Where Addressed |
| :--- | :--- | :--- |
| **STROBE** [@VonElm2007] | Eligibility, exclusions (`351/366`), missing data (`NULL ≠ 0`) | Section 2.1, 2.2, 3.1; `DATA_DICTIONARY.md` |
| **STROBE** | Descriptive statistics, effect sizes + 95% CIs, limitations | Tables 1–3; Section 4 (Limitations) |
| **FAIR4RS** [@Barker2022] | Open OSI license, CFF/CodeMeta/Zenodo metadata, unit tests | `LICENSE`, `CITATION.cff`, `codemeta.json`, `.zenodo.json` |
| **FAIR4RS** | Deterministic public reproduction capsule (`SHA-256`) | `scripts/reproduce_paper.py` (`seed=2026`, `B=5,000`) |
| **TRIPOD+AI / LLM** [@Collins2024] | Explicit split between deterministic code and LLM drafting | Section 2.4 (AI/MCP Provenance Statement) |
| **CENT 2015** [@Shamseer2015] | Prospective A–B–A N-of-1 extension protocol | `PROTOCOL_PHASE2_CENT2015.md` |

---

## References
