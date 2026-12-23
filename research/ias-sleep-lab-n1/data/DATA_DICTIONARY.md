# Data Dictionary — De-Identified 366-Day N-of-1 Wearable Sleep Archive

**License:** CC-BY-4.0 (`software/ias-sleep-lab/LICENSE-DOCS`)  
**Source Instrument:** IAS Sleep Lab 1.2.0-preview (Google Health API v4 `google-wearables` + `mainSleep` records stored in local SQLite)  
**Study Design:** Single-subject (`N = 1`) observational longitudinal archive covering 366 consecutive local calendar days (`day_index` 1–366).

## De-Identification Protocol

To permit full open peer review and computational reproducibility without disclosing personal identifiers or re-anchorable dates, all records underwent deterministic de-identification prior to publication:

1. **Relative indexing only:** Exact calendar dates (`YYYY-MM-DD`), wake dates, day-of-week labels, and month/holiday indicators were removed and replaced with sequential `day_index` (`1..366`).
2. **Relative clock times:** Bedtime and wake timestamps were converted to decimal hours relative to local midnight (`00:00`) on the wake date (`bed_hr_rel`, `wake_hr_rel`).
3. **Case-night anonymization:** The five nights with the highest reported wake-after-sleep-onset/awake duration (`awake_min`) are labeled `Case Night #1` through `Case Night #5`, with hourly bins indexed by `rel_hour` (`-7` = 17:00 prior evening through `+14` = 14:00 wake afternoon).
4. **No free text or metadata:** All journal notes, subjective tags, device serial identifiers, account emails, and OAuth tokens are excluded.

## Missing-Value Semantics (`NULL ≠ 0`)

Empty CSV cells represent **unobserved / missing values (`NA`)**, *never* zero activity or zero sleep. Correlation and bootstrap analyses enforce IAS Sleep Lab's completeness thresholds:

- **Sleep eligibility:** `sleep_status == "ok"` (exactly one `mainSleep` session ending on wake day before 15:00 local time and starting at or after 20:00 on the preceding evening).
- **Daytime step completeness:** `step_hours >= 14` (all 14 hours in local window 06:00–20:00 observed).
- **Daytime heart-rate completeness:** `hr_hours >= 14` (all 14 hours in local window 06:00–20:00 observed).
- **Evening steps completeness:** `steps_evening` is populated only when all 3 hours in 17:00–20:00 local time are observed.

---

## File 1: `n1_366day_deidentified.csv` (366 rows × 17 columns)

| Column | Type | Unit | Description |
| :--- | :--- | :--- | :--- |
| `day_index` | integer | index | Sequential activity day index (`1` to `366`), paired with the main sleep session ending on the following local day. |
| `sleep_status` | string | category | One of `ok` (`n=351`), `missing` (`n=6`), `multiple main records` (`n=7`), or `outside night window` (`n=2`). |
| `asleep_min` | integer / NA | min | Total reported minutes asleep (`minutesAsleep`) in the single eligible `mainSleep` session. |
| `awake_min` | integer / NA | min | Total reported minutes awake (`minutesAwake`) inside the `mainSleep` interval (onset latency + WASO / quiet wakefulness). |
| `tib_min` | integer / NA | min | Derived reported session span (`asleep_min + awake_min`), used as wearable time-in-bed proxy. |
| `efficiency_pct` | float / NA | % | Derived wearable sleep efficiency: `100 × asleep_min / tib_min`. |
| `bouts` | integer / NA | count | Count of reported `AWAKE` stage segments (`stagesSummary.count`). |
| `bed_hr_rel` | float / NA | hours | Sleep-session start time relative to wake midnight (`0.0` = 00:00; `-0.50` = 23:30; `+1.25` = 01:15). |
| `wake_hr_rel` | float / NA | hours | Sleep-session end time relative to wake midnight (`8.50` = 08:30). |
| `bedtime_shift_hr` | float / NA | hours | Absolute night-to-night shift `|bed_hr_rel(t) - bed_hr_rel(t-1)|` across consecutive `ok` nights. |
| `steps_day` | integer / NA | steps | Sum of wearable steps across observed hours in 06:00–20:00 local time. Filter by `step_hours >= 14` for complete days. |
| `steps_evening` | integer / NA | steps | Sum of wearable steps in 17:00–20:00 local time (populated only when all 3 hours are observed). |
| `step_hours` | integer | hours | Number of observed hourly step bins in 06:00–20:00 (0–14). |
| `day_bpm` | float / NA | bpm | Mean wearable heart rate across observed hours in 06:00–20:00. Filter by `hr_hours >= 14` for complete days. |
| `hr_hours` | integer | hours | Number of observed hourly heart-rate bins in 06:00–20:00 (0–14). |
| `exercise_min` | float | min | Overlap-free union duration of logged wearable exercise intervals during 06:00–20:00. |
| `late_exercise_min` | float | min | Overlap-free union duration of logged wearable exercise intervals during 17:00–20:00. |

---

## File 2: `case_nights_hourly_deidentified.csv` (110 rows × 4 columns)

| Column | Type | Unit | Description |
| :--- | :--- | :--- | :--- |
| `case_night` | string | label | Anonymized identifier (`Case Night #1`–`Case Night #5`), ordered descending by `awake_min`. |
| `rel_hour` | integer | hours | Relative local hour offset from wake midnight (`0` = 00:00–00:59; `-7` = 17:00–17:59 preceding day; `+14` = 14:00–14:59 wake day). |
| `steps` | integer / NA | steps | Wearable steps recorded in that hour (`NA` = sensor not worn / missing bin). |
| `bpm` | float / NA | bpm | Mean wearable heart rate in that hour (`NA` = sensor not worn / missing bin). |

## Non-Clinical Scope Note

Consumer wrist PPG/accelerometry metrics are not equivalent to clinical polysomnography (PSG). Extreme `awake_min` values may reflect physiological arousal, quiet wakefulness, restless movement, or wearable session-stitching artifacts.
