"""Build publication-grade academic Preprint PDF (ReportLab) directly from
verified outputs/reproduced_tables.json and reproduced 300-DPI PNG figures.

Uses pure ASCII/Latin-1-safe markup (<sup>, <sub>, HTML entities) so ReportLab
Helvetica renders zero missing-glyph boxes.
"""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_DIR = ROOT / "outputs"
JSON_PATH = OUT_DIR / "reproduced_tables.json"
PDF_PATH = HERE / "IAS-Sleep-Lab-N1-Preprint-v1.0.pdf"

NAVY = colors.HexColor("#0d3345")
TEAL = colors.HexColor("#14675e")
INK = colors.HexColor("#1b2a34")
MUTED = colors.HexColor("#526670")
LINE = colors.HexColor("#c7d5d4")
TINT = colors.HexColor("#f2f6f5")
WARN_BG = colors.HexColor("#fff8e8")
WARN_BORDER = colors.HexColor("#d49b27")


def fmt_hr(hr: float) -> str:
    m = int(round((hr % 24.0) * 60.0)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def fmt_p(p: float) -> str:
    if p < 1e-4:
        return f"{p:.1e}"
    return f"{p:.4f}"


def draw_chrome(canvas, doc):
    canvas.saveState()
    w, h = letter
    if doc.page > 1:
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.6)
        canvas.line(0.65 * inch, h - 0.52 * inch, w - 0.65 * inch, h - 0.52 * inch)
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.65 * inch, h - 0.45 * inch, "IAS Sleep Lab 1.2.0 & 366-Day N-of-1 Methodological Audit  |  Preprint v1.0")
        canvas.drawRightString(w - 0.65 * inch, h - 0.45 * inch, "Young (2026)  |  ORCID 0009-0003-1657-0243")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    canvas.line(0.65 * inch, 0.52 * inch, w - 0.65 * inch, 0.52 * inch)
    canvas.setFont("Helvetica", 7.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.65 * inch, 0.36 * inch, "CC-BY-4.0 (Preprint, Figures, De-Identified Data)  |  MIT (Source Code)  |  Non-Clinical Research Tool")
    canvas.drawRightString(w - 0.65 * inch, 0.36 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build():
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    meta = data["meta"]
    ov = data["overall"]
    r1 = data["regime_1"]
    r2 = data["regime_2"]
    rt = data["regime_tests"]
    cp = data["change_points"]
    cp_day = meta["primary_cp_day_index"]

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.68 * inch,
        bottomMargin=0.66 * inch,
        title="Beyond Step Count: IAS Sleep Lab 1.2.0 & 366-Day N-of-1 Audit",
        author="Rando Young (ORCID: 0009-0003-1657-0243)",
    )

    styles = getSampleStyleSheet()
    s_kicker = ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.0, textColor=TEAL, spaceAfter=5, leading=10)
    s_title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=16.5, textColor=NAVY, leading=20.5, spaceAfter=7)
    s_author = ParagraphStyle("author", fontName="Helvetica", fontSize=9.2, textColor=INK, leading=13, spaceAfter=8)
    s_h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=11.5, textColor=NAVY, leading=14.5, spaceBefore=12, spaceAfter=5, keepWithNext=True)
    s_h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.6, textColor=TEAL, leading=12.5, spaceBefore=8, spaceAfter=3.5, keepWithNext=True)
    s_body = ParagraphStyle("body", fontName="Helvetica", fontSize=8.9, textColor=INK, leading=12.4, alignment=TA_JUSTIFY, spaceAfter=5.5)
    s_abs = ParagraphStyle("abs", fontName="Helvetica", fontSize=8.4, textColor=INK, leading=11.6, alignment=TA_JUSTIFY, spaceAfter=3.5)
    s_cap = ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=7.7, textColor=MUTED, leading=10.2, spaceBefore=3, spaceAfter=8)
    s_tbl = ParagraphStyle("tbl", fontName="Helvetica", fontSize=7.2, textColor=INK, leading=9.3, alignment=TA_LEFT)
    s_tbl_b = ParagraphStyle("tblb", fontName="Helvetica-Bold", fontSize=7.2, textColor=colors.white, leading=9.2)
    s_ref = ParagraphStyle("ref", fontName="Helvetica", fontSize=7.7, textColor=INK, leading=10.3, leftIndent=14, firstLineIndent=-14, spaceAfter=3.0)
    s_note = ParagraphStyle("note", fontName="Helvetica", fontSize=7.9, textColor=colors.HexColor("#594013"), leading=10.8)

    story = []

    # Header block
    story.append(Paragraph("PREPRINT v1.0  &middot;  SLEEP INFORMATICS &amp; REPRODUCIBLE METHODS  &middot;  DECEMBER 23, 2026", s_kicker))
    story.append(Paragraph(
        "Beyond Step Count: A Local-First, Read-Only MCP Architecture for Reproducible Longitudinal Wearable Sleep Analytics and a 366-Day N-of-1 Methodological Audit",
        s_title,
    ))
    story.append(Paragraph(
        "<b>Rando Young</b><sup>1</sup> &nbsp;&middot;&nbsp; ORCID: 0009-0003-1657-0243<br/>"
        "<sup>1</sup> Independent Researcher, Project ATLAS, USA &nbsp;&middot;&nbsp; "
        "Code &amp; Data: github.com/RandoSY/project-atlas &nbsp;&middot;&nbsp; "
        "Exhibit: randosy.github.io/project-atlas/atlas/ias/sleep-lab/",
        s_author,
    ))

    # Structured Abstract Box
    abs_content = [
        Paragraph("<b>STRUCTURED ABSTRACT</b>", ParagraphStyle("ah", fontName="Helvetica-Bold", fontSize=8.3, textColor=NAVY, spaceAfter=4)),
        Paragraph(
            "<b>Background:</b> Consumer wrist wearables provide multi-year sleep and activity telemetry, yet informal analyses routinely suffer from stream conflation, zero-imputation of missing wear hours, DST misalignment, ignored serial autocorrelation, and opaque copy-paste LLM prompting.",
            s_abs,
        ),
        Paragraph(
            "<b>Objective:</b> Present <i>IAS Sleep Lab 1.2.0</i> &mdash; a local-first, single-executable laboratory exposing GUI, CLI, and SQLite-enforced read-only Model Context Protocol (MCP) interfaces &mdash; and validate its methodological safeguards on a de-identified 366-day N-of-1 longitudinal wearable archive.",
            s_abs,
        ),
        Paragraph(
            "<b>Methods:</b> Hourly wearable metrics, <i>mainSleep</i> sessions, and exercise intervals were ingested via OAuth 2.0 + PKCE from the Google Health API v4 into local SQLite enforcing NULL &ne; 0 missingness, provenance separation, and DST-safe day-to-night pairing (D &rarr; D+1). A deterministic NumPy/Pandas capsule (seed = 2026, B = 5,000) ran Pettitt non-parametric change-point tests, CUSUM 7-day block-permutation tests, calendar-aligned lag 1&ndash;7 autocorrelation, 7-day circular block-bootstrap 95% CIs, Bonferroni/BH-FDR correction, and hourly extreme-WASO autopsies.",
            s_abs,
        ),
        Paragraph(
            f"<b>Results:</b> Of 366 days, {meta['eligible_nights']} met single-session eligibility (332 days with &ge;14 h wear). While our synthetic positive control yields rho = &minus;0.876 (n = 56), real daytime steps were flat (rho = &minus;0.007, 95% block CI [&minus;0.131, +0.115], block-perm p = 0.9168). Zero of 15 activity&ndash;sleep pairs survived Bonferroni (&alpha; = 0.0033) or FDR (q &ge; 0.1140); nominal <i>late_exercise</i> associations were flagged as mirages driven by only 4/351 non-zero days. Pettitt testing detected a sharp consolidation collapse at <b>Day {cp_day}</b> (awake p = 1.5e-08; efficiency p = 3.8e-09; CUSUM block-perm p = 0.0002), 53 days <i>before</i> bedtime (Day 236) and wake time (Day 233) delayed by ~1.7 h. Median awake rose from 69.0 to 128.0 min (p = 9.7e-10) and efficiency fell from 83.7% to 72.9% (p = 2.3e-10). Hourly autopsies separated the top 5 nights into quiet-wake/possible stitching (Mode A, n = 2) vs. late-evening arousal (Mode B, n = 3).",
            s_abs,
        ),
        Paragraph(
            "<b>Conclusions:</b> Read-only MCP access over a provenance-enforcing local SQLite ledger enables reproducible, autocorrelation-robust wearable sleep science while guarding against naive step myths and sparse-data artifacts. Outputs are non-clinical and hypothesis-generating, accompanied by a ready-to-register CENT-2015 prospective N-of-1 protocol.",
            s_abs,
        ),
        Paragraph("<b>Keywords:</b> wearable telemetry &middot; sleep analytics &middot; Model Context Protocol &middot; N-of-1 &middot; Pettitt change-point &middot; circular block bootstrap &middot; FAIR4RS", ParagraphStyle("kw", fontName="Helvetica-Oblique", fontSize=7.8, textColor=MUTED, spaceBefore=3)),
    ]
    abs_tbl = Table([[abs_content]], colWidths=[7.2 * inch])
    abs_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TINT),
        ("BOX", (0, 0), (-1, -1), 0.8, LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 11),
        ("RIGHTPADDING", (0, 0), (-1, -1), 11),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(abs_tbl)
    story.append(Spacer(1, 6))

    # Ethics/Scope Callout
    warn_tbl = Table([[Paragraph(
        "<b>Scope &amp; Non-Clinical Notice:</b> Consumer wrist PPG/accelerometry is not equivalent to polysomnography (PSG). "
        "This preprint reports single-subject retrospective informatics and software methodology (MIT code; CC-BY-4.0 data/text), "
        "<i>not</i> medical advice, clinical diagnosis, or population-level efficacy. Zero calendar dates, journal notes, or OAuth secrets appear anywhere in this release.",
        s_note,
    )]], colWidths=[7.2 * inch])
    warn_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WARN_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, WARN_BORDER),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, WARN_BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(warn_tbl)

    # Section 1
    story.append(Paragraph("1. Introduction", s_h1))
    story.append(Paragraph(
        "Consumer wrist-worn photoplethysmography (PPG) and accelerometry devices generate multi-year longitudinal records of sleep duration, fragmentation, heart rate, and ambulatory activity. Validation studies against gold-standard polysomnography (PSG) establish that consumer trackers capture gross sleep&ndash;wake timing reasonably well while exhibiting systematic biases in wake-after-sleep-onset (WASO) classification and quiet wakefulness (Chinoy et al., 2021; Menghini et al., 2021). Their greatest scientific value therefore lies in disciplined within-person longitudinal tracking.",
        s_body,
    ))
    story.append(Paragraph(
        "In practice, independent investigators exploring wearable exports routinely encounter five failure modes: (1) mixing phone-derived and watch-derived totals; (2) imputing missing wear hours as zero activity; (3) misaligning midnight-crossing sleep episodes across daylight saving time (DST) transitions; (4) applying naive i.i.d. correlation tests to autocorrelated time series without multiplicity or sparsity screening; and (5) pasting partial tables into conversational LLMs with zero database audit trail. Mature open-source tools such as <i>GGIR</i> (Migueles et al., 2019) and <i>pyActigraphy</i> (Hammad et al., 2021) excel at raw accelerometry files, yet do not solve OAuth 2.0 native-app cloud ingestion or provide structured, read-only tool interfaces for LLM auditing. <b>IAS Sleep Lab 1.2.0</b> fills this gap under FAIR4RS principles (Barker et al., 2022).",
        s_body,
    ))

    # Section 2
    story.append(Paragraph("2. Methods", s_h1))
    story.append(Paragraph("2.1 System Architecture, OAuth 2.0 + PKCE &amp; Read-Only MCP Boundary", s_h2))
    story.append(Paragraph(
        "IAS Sleep Lab 1.2.0 compiles one shared Python engine (<i>lab.py</i>) and local SQLite 3 ledger into portable executables (Windows x64 and 64-bit Raspberry Pi OS) exposing three interfaces: (i) a local browser dashboard (<b>gui</b>) invoking Google Health API v4 via a user-supplied Desktop OAuth 2.0 client (Hardt, 2012) with PKCE (Sakimura et al., 2015); (ii) a scriptable JSON <b>cli</b> tested offline against a deterministic 60-day synthetic benchmark (seed = 815); and (iii) a FastMCP <i>stdio</i> server (<b>mcp</b>) with zero network listener, zero cloud credentials, and free-text journal notes stripped. Crucially, read-only access is enforced inside SQLite via <code>?mode=ro</code> URI opening and <code>PRAGMA query_only=ON</code> rather than relying solely on advisory annotations. Ingestion executes in 13-day transactional chunks with rollback protection and enforces <code>google-wearables</code> vs. <code>all-sources</code> provenance separation, NULL &ne; 0 missing-hour semantics (&ge;14 observed hours in 06:00&ndash;20:00 required for daily correlations), DST-safe activity-day to wake-day pairing (D &rarr; D+1), and sorted interval union over logged workouts.",
        s_body,
    ))

    story.append(Paragraph("2.2 De-Identification &amp; Cohort Eligibility", s_h2))
    story.append(Paragraph(
        "Three hundred sixty-six consecutive local calendar days of single-subject (N = 1) wearable records were exported read-only and deterministically scrubbed before entering the public capsule (<i>research/ias-sleep-lab-n1/data/</i>): exact calendar dates, weekday labels, and month markers were replaced with sequential <code>day_index</code> (1&ndash;366); bedtime and wake timestamps became decimal hours relative to wake-date local midnight (<code>bed_hr_rel</code>, <code>wake_hr_rel</code>); the five highest-WASO nights were labeled <i>Case Night #1&ndash;#5</i> indexed by <code>rel_hour</code> (&minus;7 to +14); and all free-text notes, emails, and device IDs were stripped.",
        s_body,
    ))

    story.append(Paragraph("2.3 Statistical Analysis Plan (Pure NumPy/Pandas, Seed = 2026)", s_h2))
    story.append(Paragraph(
        "All tables and figures were reproduced deterministically from the de-identified public CSVs (byte-identical SHA-256 across repeated runs: <code>4988A85A...C62FD654</code>). Single structural breaks were tested with the exact non-parametric Pettitt test (Pettitt, 1979) and cross-validated against a standardized CUSUM statistic calibrated via 5,000 contiguous 7-day block permutations to account for serial correlation. Calendar-aligned lag 1&ndash;7 autocorrelation functions (ACF) quantified persistence and weekly rhythmicity. For all 15 daytime activity&ndash;sleep pairs and 8 timing/time-in-bed/persistence pairs, we computed Spearman rank correlation (average-tie ranks), exact Student-<i>t</i> naive two-tailed p-values, <b>7-day circular moving-block bootstrap 95% CIs</b> (B = 5,000; Politis &amp; Romano, 1994), and <b>7-day block-permutation p-values</b>. Multiplicity was controlled via Bonferroni (&alpha; = 0.05/15 = 0.00333) and Benjamini-Hochberg FDR q-values (Benjamini &amp; Hochberg, 1995), with <code>n_nonzero</code> reported per predictor to flag sparse-data artifacts.",
        s_body,
    ))

    story.append(Paragraph("2.4 Ethics, Self-Experimentation &amp; AI/MCP Provenance", s_h2))
    story.append(Paragraph(
        "This retrospective analysis examines strictly single-subject, author-owned wearable records collected without external participants or clinical intervention, exempt under autobiographical self-experimentation norms. Aligned with TRIPOD+AI transparency principles (Collins et al., 2024), all numeric values, statistics, and plots were produced exclusively by deterministic local Python/SQLite execution; LLM assistance via the read-only MCP boundary was restricted to hypothesis framing, literature cross-checking, and narrative drafting under human verification.",
        s_body,
    ))

    # Section 3
    story.append(Paragraph("3. Results", s_h1))
    story.append(Paragraph("3.1 Cohort Completeness &amp; Two-Stage Regime Shift", s_h2))
    story.append(Paragraph(
        f"Of 366 consecutive days, <b>{meta['eligible_nights']} nights (95.9%)</b> were eligible (7 multiple main records, 6 missing, 2 outside window); 332 days achieved full 14-hour daytime wear coverage. Overall median sleep duration was <b>{ov['asleep_med']:.0f} min</b> ({ov['pct_asleep_lt_6h']}% &lt;6 h; {ov['pct_asleep_ge_7h']}% &ge;7 h), median awake <b>{ov['awake_med']:.0f} min</b> (mean {ov['awake_mean']:.1f}; {ov['pct_awake_ge_120']}% &ge;120 min), and median efficiency <b>{ov['eff_med']:.1f}%</b>. Exact Pettitt testing pinpointed a simultaneous break in <code>awake_min</code> (K<sub>T</sub> = {cp['awake_min']['K_T']:.0f}, p = {fmt_p(cp['awake_min']['p_pettitt'])}) and <code>efficiency_pct</code> (K<sub>T</sub> = {cp['efficiency_pct']['K_T']:.0f}, p = {fmt_p(cp['efficiency_pct']['p_pettitt'])}) at <b>Day {cp_day}</b> (both CUSUM block-perm p = 0.0002) &mdash; <b>53 days earlier</b> than shifts in <code>asleep_min</code> (Day {cp['asleep_min']['cp_day_index']}, p = 0.0042), <code>wake_hr_rel</code> (Day {cp['wake_hr_rel']['cp_day_index']}, p = {fmt_p(cp['wake_hr_rel']['p_pettitt'])}), and <code>bed_hr_rel</code> (Day {cp['bed_hr_rel']['cp_day_index']}, p = {fmt_p(cp['bed_hr_rel']['p_pettitt'])}).",
        s_body,
    ))

    # Figure 1
    fig1 = OUT_DIR / "fig1_longitudinal_changepoint.png"
    story.append(KeepTogether([
        Image(str(fig1), width=7.1 * inch, height=4.31 * inch),
        Paragraph(
            f"<b>Figure 1.</b> Longitudinal trajectory of reported awake duration (n = 351 eligible nights) with 14-night rolling median, Pettitt change-point marker at <b>Day {cp_day}</b> (p = 1.5e-08), and standardized CUSUM statistic (max |CUSUM| = 3.252, 7-day block-permutation p = 0.0002).",
            s_cap,
        ),
    ]))

    # Table 1 + Figure 2
    t1_rows = [
        [Paragraph("Metric", s_tbl_b), Paragraph("Overall (n=351)", s_tbl_b), Paragraph(f"Regime 1 (D1&ndash;{cp_day-1}, n={r1['n']})", s_tbl_b), Paragraph(f"Regime 2 (D{cp_day}&ndash;366, n={r2['n']})", s_tbl_b), Paragraph("MW-U p", s_tbl_b)],
        [Paragraph("Asleep median (min) [IQR]", s_tbl), Paragraph(f"{ov['asleep_med']:.1f} [{ov['asleep_iqr'][0]:.0f}&ndash;{ov['asleep_iqr'][1]:.0f}]", s_tbl), Paragraph(f"{r1['asleep_med']:.1f} [{r1['asleep_iqr'][0]:.0f}&ndash;{r1['asleep_iqr'][1]:.0f}]", s_tbl), Paragraph(f"{r2['asleep_med']:.1f} [{r2['asleep_iqr'][0]:.0f}&ndash;{r2['asleep_iqr'][1]:.0f}]", s_tbl), Paragraph(fmt_p(rt['asleep_min']['p_mw']), s_tbl)],
        [Paragraph("Awake median (min) [IQR]", s_tbl), Paragraph(f"{ov['awake_med']:.1f} [{ov['awake_iqr'][0]:.0f}&ndash;{ov['awake_iqr'][1]:.0f}]", s_tbl), Paragraph(f"{r1['awake_med']:.1f} [{r1['awake_iqr'][0]:.0f}&ndash;{r1['awake_iqr'][1]:.0f}]", s_tbl), Paragraph(f"{r2['awake_med']:.1f} [{r2['awake_iqr'][0]:.0f}&ndash;{r2['awake_iqr'][1]:.0f}]", s_tbl), Paragraph(fmt_p(rt['awake_min']['p_mw']), s_tbl)],
        [Paragraph("Efficiency median (%) [IQR]", s_tbl), Paragraph(f"{ov['eff_med']:.1f} [{ov['eff_iqr'][0]:.1f}&ndash;{ov['eff_iqr'][1]:.1f}]", s_tbl), Paragraph(f"{r1['eff_med']:.1f} [{r1['eff_iqr'][0]:.1f}&ndash;{r1['eff_iqr'][1]:.1f}]", s_tbl), Paragraph(f"{r2['eff_med']:.1f} [{r2['eff_iqr'][0]:.1f}&ndash;{r2['eff_iqr'][1]:.1f}]", s_tbl), Paragraph(fmt_p(rt['efficiency_pct']['p_mw']), s_tbl)],
        [Paragraph("TIB proxy median (min)", s_tbl), Paragraph(f"{ov['tib_med']:.1f}", s_tbl), Paragraph(f"{r1['tib_med']:.1f}", s_tbl), Paragraph(f"{r2['tib_med']:.1f}", s_tbl), Paragraph(fmt_p(rt['tib_min']['p_mw']), s_tbl)],
        [Paragraph("Bedtime / Wake time (local)", s_tbl), Paragraph(f"{fmt_hr(ov['bed_hr_med'])} / {fmt_hr(ov['wake_hr_med'])}", s_tbl), Paragraph(f"{fmt_hr(r1['bed_hr_med'])} / {fmt_hr(r1['wake_hr_med'])}", s_tbl), Paragraph(f"{fmt_hr(r2['bed_hr_med'])} / {fmt_hr(r2['wake_hr_med'])}", s_tbl), Paragraph(f"{fmt_p(rt['bed_hr_rel']['p_mw'])} / {fmt_p(rt['wake_hr_rel']['p_mw'])}", s_tbl)],
        [Paragraph("Nights &lt;75% efficiency (%)", s_tbl), Paragraph(f"{ov['pct_eff_lt_75']:.1f}%", s_tbl), Paragraph(f"{r1['pct_eff_lt_75']:.1f}%", s_tbl), Paragraph(f"{r2['pct_eff_lt_75']:.1f}%", s_tbl), Paragraph("&mdash;", s_tbl)],
        [Paragraph("Nights &ge;120 min awake (%)", s_tbl), Paragraph(f"{ov['pct_awake_ge_120']:.1f}%", s_tbl), Paragraph(f"{r1['pct_awake_ge_120']:.1f}%", s_tbl), Paragraph(f"{r2['pct_awake_ge_120']:.1f}%", s_tbl), Paragraph("&mdash;", s_tbl)],
    ]
    t1 = Table(t1_rows, colWidths=[1.85 * inch, 1.32 * inch, 1.48 * inch, 1.50 * inch, 1.05 * inch], repeatRows=1)
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
        ("GRID", (0, 0), (-1, -1), 0.45, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([
        Paragraph(f"<b>Table 1.</b> Overall cohort and pre- vs. post-change-point sleep metrics (Pettitt split at Day {cp_day}).", s_cap),
        t1,
        Spacer(1, 7),
    ]))

    fig2 = OUT_DIR / "fig2_regime_distributions.png"
    story.append(KeepTogether([
        Image(str(fig2), width=7.1 * inch, height=2.69 * inch),
        Paragraph("<b>Figure 2.</b> Pre- vs. post-change-point distributions for awake duration (A), efficiency bands (B), and local wake clock time (C), with two-sided Mann-Whitney U p-values.", s_cap),
    ]))

    # Section 3.2 + Table 2
    story.append(Paragraph("3.2 Daytime Activity Null Results &amp; Sparse-Predictor Mirage", s_h2))
    story.append(Paragraph(
        "In the offline synthetic bench fixture (seed = 815), daytime steps strongly predict awake minutes (rho = &minus;0.876, n = 56). Across the real 366-day archive, <b>0 of 15</b> activity&ndash;sleep pairs survived Bonferroni (&alpha; = 0.0033) or BH-FDR (q &lt; 0.05) correction (Table 2). The two lowest nominal p-values both involve <code>late_exercise_min</code>, which was non-zero on only <b>4 of 351</b> eligible nights &mdash; a textbook sparse-data mirage caught automatically by reporting <code>n_nonzero</code> alongside multiplicity-adjusted block-permutation inference.",
        s_body,
    ))

    t2_rows = [[
        Paragraph("Predictor (X)", s_tbl_b), Paragraph("Outcome (Y)", s_tbl_b), Paragraph("n", s_tbl_b),
        Paragraph("n_nz", s_tbl_b), Paragraph("rho", s_tbl_b), Paragraph("95% Block CI", s_tbl_b),
        Paragraph("Naive p", s_tbl_b), Paragraph("Block p", s_tbl_b), Paragraph("FDR q", s_tbl_b), Paragraph("Bonf", s_tbl_b),
    ]]
    for r in data["table2_activity_15"]:
        x_lbl = r["x"] + ("*" if r["n_nonzero"] <= 5 else "")
        t2_rows.append([
            Paragraph(x_lbl, s_tbl), Paragraph(r["y"], s_tbl), Paragraph(str(r["n"]), s_tbl),
            Paragraph(str(r["n_nonzero"]), s_tbl), Paragraph(f"{r['rho']:+.3f}", s_tbl),
            Paragraph(f"[{r['boot_ci_lo']:+.3f}, {r['boot_ci_hi']:+.3f}]", s_tbl),
            Paragraph(fmt_p(r["p_naive"]), s_tbl), Paragraph(fmt_p(r["p_block_perm"]), s_tbl),
            Paragraph(f"{r['fdr_q_block']:.4f}", s_tbl), Paragraph("YES" if r["bonf_block"] else "no", s_tbl),
        ])
    t2 = Table(t2_rows, colWidths=[1.28 * inch, 0.85 * inch, 0.38 * inch, 0.42 * inch, 0.54 * inch, 1.24 * inch, 0.68 * inch, 0.68 * inch, 0.63 * inch, 0.50 * inch], repeatRows=1)
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 2.9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.9),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(KeepTogether([
        Paragraph("<b>Table 2.</b> All 15 daytime activity &times; sleep outcome pairs sorted by |rho| (Bonferroni &alpha; = 0.00333; *sparse predictor: 4/351 non-zero days).", s_cap),
        t2,
    ]))

    # Section 3.3 + Table 3 + Figure 3
    story.append(Paragraph("3.3 Timing, Time-in-Bed Consolidation, ACF &amp; Two-Mode Autopsy", s_h2))
    acf = data["acf"]
    story.append(Paragraph(
        f"Calendar-aligned ACF confirmed significant serial dependence justifying 7-day block resampling: <code>awake_min</code> lag-1 r = {acf['awake_min'][0]['r']:+.3f} and lag-7 r = {acf['awake_min'][6]['r']:+.3f}; <code>efficiency_pct</code> lag-1 r = {acf['efficiency_pct'][0]['r']:+.3f} and lag-7 r = {acf['efficiency_pct'][6]['r']:+.3f}; <code>asleep_min</code> lag-1 r = {acf['asleep_min'][0]['r']:+.3f} (short-night rebound) and lag-7 r = {acf['asleep_min'][6]['r']:+.3f}. Unlike daytime activity volume, <b>7 of 8</b> timing, time-in-bed, and persistence pairs survived Bonferroni correction under block-permutation inference (Table 3, Figure 3A).",
        s_body,
    ))

    t3_rows = [[
        Paragraph("Relationship", s_tbl_b), Paragraph("n", s_tbl_b), Paragraph("rho", s_tbl_b),
        Paragraph("95% Block CI", s_tbl_b), Paragraph("Naive p", s_tbl_b), Paragraph("Block-Perm p", s_tbl_b), Paragraph("Bonf?", s_tbl_b),
    ]]
    for r in data["table3_timing_persistence"]:
        lbl = r["label"].replace("->", "&rarr;")
        t3_rows.append([
            Paragraph(lbl, s_tbl), Paragraph(str(r["n"]), s_tbl), Paragraph(f"{r['rho']:+.3f}", s_tbl),
            Paragraph(f"[{r['boot_ci_lo']:+.3f}, {r['boot_ci_hi']:+.3f}]", s_tbl),
            Paragraph(fmt_p(r["p_naive"]), s_tbl), Paragraph(fmt_p(r["p_block_perm"]), s_tbl),
            Paragraph("YES" if r["bonf_block"] else "no", s_tbl),
        ])
    t3 = Table(t3_rows, colWidths=[2.20 * inch, 0.45 * inch, 0.60 * inch, 1.45 * inch, 0.85 * inch, 0.95 * inch, 0.70 * inch], repeatRows=1)
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([
        Paragraph("<b>Table 3.</b> Timing, time-in-bed proxy, and lag-1 persistence relationships (7-day circular block bootstrap, B = 5,000).", s_cap),
        t3,
        Spacer(1, 6),
    ]))

    fig3 = OUT_DIR / "fig3_bootstrap_forest_autopsy.png"
    story.append(KeepTogether([
        Image(str(fig3), width=7.15 * inch, height=3.13 * inch),
        Paragraph("<b>Figure 3.</b> (A) Forest plot comparing timing/persistence predictors against null daytime activity and the sparse late-exercise mirage (4/351 non-zero days). (B) Hourly heart-rate profiles separating extreme-WASO nights into Mode A (quiet wake / possible stitching) vs. Mode B (late-evening arousal).", s_cap),
    ]))

    t4_rows = [[
        Paragraph("Case Night", s_tbl_b), Paragraph("Awake", s_tbl_b), Paragraph("Asleep", s_tbl_b),
        Paragraph("Eff %", s_tbl_b), Paragraph("Bed&ndash;Wake", s_tbl_b), Paragraph("Eve Steps", s_tbl_b),
        Paragraph("Eve Peak HR", s_tbl_b), Paragraph("Ovn Min HR", s_tbl_b), Paragraph("Wearable Phenotype", s_tbl_b),
    ]]
    for r in data["table4_autopsy_top5"]:
        t4_rows.append([
            Paragraph(r["case_night"], s_tbl), Paragraph(f"{r['awake_min']} m", s_tbl),
            Paragraph(f"{r['asleep_min']} m", s_tbl), Paragraph(f"{r['eff_pct']}%", s_tbl),
            Paragraph(f"{r['bed_rel']}&ndash;{r['wake_rel']}", s_tbl),
            Paragraph(str(r["eve_steps_sum"]), s_tbl), Paragraph(f"{r['eve_bpm_max']} bpm", s_tbl),
            Paragraph(f"{r['ovn_bpm_min']} bpm", s_tbl), Paragraph(r["mode"], s_tbl),
        ])
    t4 = Table(t4_rows, colWidths=[0.85 * inch, 0.50 * inch, 0.50 * inch, 0.45 * inch, 0.80 * inch, 0.58 * inch, 0.68 * inch, 0.68 * inch, 2.16 * inch], repeatRows=1)
    t4.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([
        Paragraph("<b>Table 4.</b> De-identified hourly autopsy of the five highest-WASO nights (relative hours &minus;5 to &minus;1 evening; +1 to +7 overnight).", s_cap),
        t4,
    ]))

    # Section 4: Discussion & Limitations
    story.append(Paragraph("4. Discussion &amp; Limitations", s_h1))
    story.append(Paragraph(
        "Three lessons emerge. First, architectural discipline eliminates silent self-tracking falsehoods: enforcing NULL &ne; 0, provenance separation, SQLite read-only MCP boundaries, and sparse-predictor flags prevents both naive null-activity myths and spurious late-exercise narratives. Second, exact Pettitt and CUSUM block-permutation testing outperformed visual midpoint splitting and uncovered a <b>53-day lead&ndash;lag pattern</b>: fragmentation rose sharply at Day 180 while median bedtime and wake time delayed by ~1.7 hours at Days 231&ndash;236. This sequence parallels Spielman's behavioral model (Spielman et al., 1987), where prolonged time in bed and conditioned wakefulness precede schedule drift &mdash; motivating prospective time-in-bed consolidation and fixed wake-anchor trials rather than step-count goals alone. Third, Mode A vs. Mode B phenotypes illustrate why wearable outliers must be audited hourly rather than taken as clinical diagnoses.",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Key Limitations:</b> (1) Single-subject observational design (N = 1; no causal or population-level claims); (2) consumer wrist PPG/accelerometry lacks PSG validation and can conflate quiet wakefulness or session stitching with true wakefulness; (3) unmeasured confounders (caffeine, alcohol, illness, medications, travel, light exposure); and (4) algebraic coupling within <code>tib_min = asleep_min + awake_min</code>, requiring joint interpretation with independent clock-time and lag-1 metrics.",
        s_body,
    ))

    # Section 5: Availability & References
    story.append(Paragraph("5. Availability, Licensing &amp; Next Steps", s_h1))
    story.append(Paragraph(
        "<b>Code (MIT License) &amp; Data (CC-BY-4.0):</b> All source code, unit tests, portable binaries, JOSS software paper (<i>software/ias-sleep-lab/paper/paper.md</i>), FAIR4RS metadata (<i>CITATION.cff</i>, <i>codemeta.json</i>, <i>.zenodo.json</i>), de-identified CSVs, <i>reproduce_paper.py</i>, and the ready-to-register CENT-2015 Phase 2 protocol (<i>PROTOCOL_PHASE2_CENT2015.md</i>) are publicly hosted at <b>https://github.com/RandoSY/project-atlas</b>. Raw SQLite databases, calendar dates, free-text notes, and OAuth secrets remain strictly local. <b>Competing interests:</b> None. <b>Funding:</b> Independent self-funded research.",
        s_body,
    ))

    story.append(Paragraph("References", s_h1))
    refs = [
        "Barker, M., Chue Hong, N. P., Katz, D. S., et al. (2022). Introducing the FAIR Principles for research software. <i>Scientific Data</i>, 9(1), 622. doi:10.1038/s41597-022-01710-x",
        "Benjamini, Y., &amp; Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. <i>J. R. Stat. Soc. B</i>, 57(1), 289&ndash;300. doi:10.1111/j.2517-6161.1995.tb02031.x",
        "Chinoy, E. D., Cuellar, J. A., Huwa, K. E., et al. (2021). Performance of seven consumer sleep-tracking devices compared with polysomnography. <i>Sleep</i>, 44(5), zsaa291. doi:10.1093/sleep/zsaa291",
        "Collins, G. S., Moons, K. G. M., Dhiman, P., et al. (2024). TRIPOD+AI statement: updated guidance for reporting clinical prediction models. <i>BMJ</i>, 385, e078378. doi:10.1136/bmj-2023-078378",
        "Hammad, G., Reyt, M., Beliy, N., et al. (2021). pyActigraphy: Open-source python package for actigraphy data visualization and analysis. <i>PLOS Comput. Biol.</i>, 17(10), e1009514. doi:10.1371/journal.pcbi.1009514",
        "Hardt, D. (2012). The OAuth 2.0 Authorization Framework. <i>IETF RFC 6749</i>. doi:10.17487/RFC6749",
        "Menghini, L., Cellini, N., Goldstone, A., Baker, F. C., &amp; de Zambotti, M. (2021). A standardized framework for testing the performance of sleep-tracking technology. <i>Sleep</i>, 44(2), zsaa170. doi:10.1093/sleep/zsaa170",
        "Migueles, J. H., Rowlands, A. V., Huber, F., Sabia, S., &amp; van Hees, V. T. (2019). GGIR: A research community-driven open source R package for accelerometer data. <i>J. Meas. Phys. Behav.</i>, 2(3), 188&ndash;196. doi:10.1123/jmpb.2018-0063",
        "Pettitt, A. N. (1979). A non-parametric approach to the change-point problem. <i>J. R. Stat. Soc. C</i>, 28(2), 126&ndash;135. doi:10.2307/2346729",
        "Politis, D. N., &amp; Romano, J. P. (1994). The stationary bootstrap. <i>JASA</i>, 89(428), 1303&ndash;1313. doi:10.1080/01621459.1994.10476870",
        "Sakimura, N., Bradley, J., &amp; Agarwal, N. (2015). Proof Key for Code Exchange by OAuth Public Clients. <i>IETF RFC 7636</i>. doi:10.17487/RFC7636",
        "Shamseer, L., Sampson, M., Bukutu, C., et al. (2015). CONSORT extension for reporting N-of-1 trials (CENT) 2015. <i>BMJ</i>, 350, h1793. doi:10.1136/bmj.h1793",
        "Spielman, A. J., Saskin, P., &amp; Thorpy, M. J. (1987). Treatment of chronic insomnia by restriction of time in bed. <i>Sleep</i>, 10(1), 45&ndash;56. doi:10.1093/sleep/10.1.45",
        "von Elm, E., Altman, D. G., Egger, M., et al. (2007). The STROBE statement: guidelines for reporting observational studies. <i>The Lancet</i>, 370(9596), 1453&ndash;1457. doi:10.1016/S0140-6736(07)61602-X",
    ]
    for ref in refs:
        story.append(Paragraph(ref, s_ref))

    doc.build(story, onFirstPage=draw_chrome, onLaterPages=draw_chrome)
    print(f"Built {PDF_PATH.name}: {PDF_PATH.stat().st_size:,} bytes")


if __name__ == "__main__":
    build()
