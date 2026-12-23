# IAS Sleep Lab — 366-Day De-Identified N-of-1 Research Archive

**Author:** Rando Young (ORCID: [0009-0003-1657-0243](https://orcid.org/0009-0003-1657-0243)) · Independent Researcher, Project ATLAS  
**Licenses:** MIT (`software/ias-sleep-lab/LICENSE`) for code · CC-BY-4.0 (`software/ias-sleep-lab/LICENSE-DOCS`) for data, figures, and manuscript text  
**Interactive Exhibit:** <https://randosy.github.io/project-atlas/atlas/ias/sleep-lab/>

> *Beyond Step Count: A Local-First, Read-Only MCP Architecture for Reproducible Longitudinal Wearable Sleep Analytics and a 366-Day N-of-1 Methodological Audit.*

## Archive Contents

| Path | Description |
| :--- | :--- |
| [`data/n1_366day_deidentified.csv`](data/n1_366day_deidentified.csv) | 366-day de-identified daily dataset (`day_index` 1–366, relative clock hours, zero calendar dates/notes/PII). |
| [`data/case_nights_hourly_deidentified.csv`](data/case_nights_hourly_deidentified.csv) | Relative hourly steps and mean BPM for `Case Night #1–#5` (Mode A vs. Mode B extreme WASO autopsy). |
| [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md) | Complete variable dictionary, `NA ≠ 0` semantics, and de-identification protocol. |
| [`scripts/reproduce_paper.py`](scripts/reproduce_paper.py) | Self-contained pure NumPy/Pandas/Matplotlib script (`seed=2026`, `B=5,000`, `block_len=7`) regenerating all tables & figures. |
| [`outputs/reproduced_tables.md`](outputs/reproduced_tables.md) | Human-readable reproduced Tables 1–4, Pettitt & CUSUM tests, and ACF summary. |
| [`outputs/reproduced_tables.json`](outputs/reproduced_tables.json) | Machine-verified deterministic JSON output (`SHA-256` identical across runs). |
| [`manuscript/IAS-Sleep-Lab-N1-Preprint-v1.0.pdf`](manuscript/IAS-Sleep-Lab-N1-Preprint-v1.0.pdf) | Full formatted IMRaD academic preprint PDF ready for OSF Preprints. |
| [`manuscript/manuscript.md`](manuscript/manuscript.md) | Canonical Markdown manuscript source + [`references.bib`](manuscript/references.bib). |
| [`manuscript/IAS-Sleep-Lab-N1-Manuscript.docx`](manuscript/IAS-Sleep-Lab-N1-Manuscript.docx) | Pandoc-exported Word manuscript for *JMIR Formative Research* / editorial submission. |
| [`manuscript/IAS-Sleep-Lab-N1-Manuscript.tex`](manuscript/IAS-Sleep-Lab-N1-Manuscript.tex) | Pandoc-exported LaTeX source for *SLEEP Advances* / Overleaf. |
| [`PROTOCOL_PHASE2_CENT2015.md`](PROTOCOL_PHASE2_CENT2015.md) | OSF pre-registration protocol for an optional prospective 6-week A–B–A N-of-1 trial. |
| [`COLLABORATOR_BRIEF.md`](COLLABORATOR_BRIEF.md) | 1-page executive brief for academic & clinical collaborators. |
| [`PUBLICATION_CHECKLIST.md`](PUBLICATION_CHECKLIST.md) | Step-by-step release playbook (Zenodo DOI → OSF Preprints → JOSS → journal submission). |

## Reproduce Everything From Scratch

```bash
cd research/ias-sleep-lab-n1
python scripts/reproduce_paper.py
```

Requires only `numpy`, `pandas`, and `matplotlib` — zero cloud credentials, zero private SQLite archives.
