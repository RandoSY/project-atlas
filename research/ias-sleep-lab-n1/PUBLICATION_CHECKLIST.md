# Academic Publication & Dissemination Checklist

**Author:** Rando Young  
**ORCID iD:** `0009-0003-1657-0243` (<https://orcid.org/0009-0003-1657-0243>)  
**Repository:** <https://github.com/RandoSY/project-atlas>  
**Target Tracks:**  
- **Track 1:** *Journal of Open Source Software* (**JOSS**) + **Zenodo DOI**  
- **Track 2:** **OSF Preprints** → ***SLEEP Advances*** or ***JMIR Formative Research***

Everything inside the repository has been staged, privacy-audited, and reproducibly compiled. Complete the **5 external portal steps below** in order (total active time: ~25–35 minutes).

---

## Step 1 — Mint Your Permanent Zenodo DOI (5 min)

1. Go to <https://zenodo.org/account/settings/github/> and sign in with **GitHub** (`RandoSY`).
2. Locate **`RandoSY/project-atlas`** and toggle the switch **ON**.
3. On GitHub, go to **Releases → Draft a new release**:
   - **Tag:** `ias-sleep-lab-v1.2.0`
   - **Title:** `IAS Sleep Lab v1.2.0 — Software, JOSS Paper & 366-Day N-of-1 Reproducibility Capsule`
   - Attach `software/ias-sleep-lab/v1.2.0-preview/IAS-Sleep-Lab-1.2.0-preview.zip` (optional; Zenodo snapshots the repo tag automatically).
   - Click **Publish release**.
4. Wait ~2 minutes, refresh Zenodo, and copy your newly minted **DOI** (format: `10.5281/zenodo.XXXXXXX`).
5. Paste that DOI into:
   - `software/ias-sleep-lab/CITATION.cff` (uncomment `# doi:`)
   - `research/ias-sleep-lab-n1/manuscript/manuscript.md` (Code/Data Availability section)
   - `web/atlas/ias/sleep-lab/index.html` (citation block)

---

## Step 2 — Post Track 2 Preprint on OSF Preprints (10 min)

*Why OSF Preprints first?* OSF accepts documented single-author self-experimentation immediately, assigns a **free Crossref DOI**, and gets indexed by **Google Scholar** within ~1–2 weeks. (Wait to try `medRxiv` only if you obtain a formal IRB "Not Human Subjects Research" letter.)

1. Sign in at <https://osf.io/preprints/> using your **ORCID** (`0009-0003-1657-0243`).
2. Click **Add a preprint** → select **OSF Preprints** (subjects: *Sleep and Circadian Rhythms*, *Biomedical Informatics*, *Digital Health*).
3. Upload: `research/ias-sleep-lab-n1/manuscript/IAS-Sleep-Lab-N1-Preprint-v1.0.pdf`.
4. License: **CC-By Attribution 4.0 International**.
5. Supplemental Materials / Project Link: paste your GitHub repo URL + Zenodo DOI.
6. Confirm the Ethics / Non-Medical Device disclosure is visible, then click **Submit**.

---

## Step 3 — Submit Track 1 Software Paper to JOSS (10 min)

*Pre-flight check (all complete in this repo):*
- [x] OSI-approved license (`software/ias-sleep-lab/LICENSE` — MIT)
- [x] `CONTRIBUTING.md` & `CODE_OF_CONDUCT.md`
- [x] Automated offline unit tests (`test_ias.py`, `test_lab.py`, `verify.py`)
- [x] Concise paper (`software/ias-sleep-lab/paper/paper.md` + `paper.bib` + `fig_architecture.png`)
- [x] Machine-readable citation metadata (`CITATION.cff`, `codemeta.json`, `.zenodo.json`)

1. Open <https://joss.theoj.org/papers/new> and sign in with **ORCID**.
2. Enter:
   - **Repository URL:** `https://github.com/RandoSY/project-atlas`
   - **Software version:** `1.2.0-preview`
   - **Paper path note:** `software/ias-sleep-lab/paper/paper.md`
   - **Note on monorepo:** Briefly mention in the submission comment that `IAS Sleep Lab` lives under `software/ias-sleep-lab/` inside the `Project ATLAS` monorepo (if the JOSS automated bot prefers a standalone mirror repo, you can split `software/ias-sleep-lab/` + `research/ias-sleep-lab-n1/` into a dedicated repo `RandoSY/ias-sleep-lab` with one command!).
3. Review the generated JOSS proof PDF and submit for open GitHub-issue peer review.

---

## Step 4 — Journal Submission for Track 2 (Optional Next Milestone)

Use the Pandoc-exported files inside `research/ias-sleep-lab-n1/manuscript/`:
- **Overleaf / *SLEEP Advances* (Oxford University Press):** upload `IAS-Sleep-Lab-N1-Manuscript.tex`, `references.bib`, and `outputs/fig1..3*.png`.
- ***JMIR Formative Research* (Journal of Medical Internet Research):** upload `IAS-Sleep-Lab-N1-Manuscript.docx` (structured abstract matches JMIR's exact *Background / Objective / Methods / Results / Conclusions* headings).
- **Important editor note:** Attach a 1-paragraph cover letter emphasizing *open-source methods + methodological audit* rather than clinical efficacy claims, and include the `Ethics & Self-Experimentation Statement`.

---

## Step 5 — Optional Collaboration & Prospective Phase 2

1. Email or message 2–3 sleep-medicine researchers, chronobiologists, or digital-health faculty sharing the live exhibit URL (`https://randosy.github.io/project-atlas/atlas/ias/sleep-lab/`), your OSF Preprint DOI, and `COLLABORATOR_BRIEF.md`.
2. Before attempting any multi-week sleep-window intervention on yourself, register `PROTOCOL_PHASE2_CENT2015.md` on **OSF Registries** (`https://osf.io/registries/`) so Phase 2 is truly pre-registered.
