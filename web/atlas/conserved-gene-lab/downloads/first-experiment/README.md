# Flagship experiment — one conserved molecular machine

**Primary finding:** The selected bacterial and human fumarase proteins share 280 identical amino acids across 462 alignment columns (60.61%), spanning 98.50% and 90.39% of the two complete sequences. Eleven composition-preserving shuffled controls failed the prespecified teaching criteria (identity ≥55% and coverage ≥80% of both proteins). The result agrees closely with the published 60% comparison.

Both proteins are annotated fumarate hydratases (EC 4.2.1.2): fumarate + water ⇌ L-malate. The experiment demonstrates extensive sequence conservation consistent with homology and retention of the same annotated biochemical role. It does not measure catalytic rate, prove interchangeability, date the divergence or establish descent from modern E. coli. The pair was selected as a positive example.

## Evidence replay (5 December 2026)

Run the original beginner program first. The additional `python flagship_audit.py` produces the full alignment and eleven controls. [Archived executed data](flagship-results.json) includes the actual aligned strings. In the replay, Biopython 1.86 reproduced 280/462 and the original shuffled control 22/85; ten more seeded controls (100–109) all failed. The extended wrapper is provided for reproduction; the equivalent analysis was executed, not an independent replication of the biology.

No GPU required. See the original instructions below. Catalase remains a complementary observable chemistry exercise; the E. coli KatE/human CAT sequence comparison is not claimed as completed here.

## Original beginner experiment
One question. Two proteins. One result you can reproduce yourself.

**No GPU, electronics or genomics training required.** You need Python 3 and an internet connection to install Biopython. You can also read the evidence without installing anything.

## 1 — Observer: understand the question
Do bacteria and humans share recognizable molecular machinery? A gene can encode a protein, a chain of amino acids that performs a cellular task. Fumarase helps process nutrients in cellular metabolism. Compare the order of its amino acids in two species, not their complete DNA.

**Hypothesis:** the selected fumarase pair shares at least 55% exact amino-acid identity over at least 80% of both proteins. These teaching thresholds are not a universal rule for homology. Write your prediction before running.

## 2 — Experimenter: reproduce a scientific observation
Download [experiment.py](experiment.py) and [fumarase.fa](fumarase.fa) into the same folder. The FASTA contains two real protein records: bacterial [P05042](https://www.uniprot.org/uniprotkb/P05042/entry) and human [P07954](https://www.uniprot.org/uniprotkb/P07954/entry). Each header starts with > and the following letters encode amino acids. These are archived UniProt sequences (SV 1 and 3, retrieved December 3, 2026).

Open a terminal in that folder (Windows: type cmd in File Explorer's address bar).
```text
python -m pip install biopython==1.86
python experiment.py
```
On Windows, substitute py for python if needed; on macOS/Linux, python3. If your system requires an isolated environment, use python -m venv .venv, activate it, then install Biopython.

**Expected output, actually reproduced with Biopython 1.86 on December 3, 2026:**
```text
Proteins: P05042 (467 residues), P07954 (510 residues)
Actual proteins: 280/462 identical = 60.61%
Coverage: 98.50% and 90.39%
Criterion: MET
Shuffled control: 22/85 identical = 25.88%
Coverage: 18.20% and 15.10%
Criterion: NOT MET
```

Identity is identical amino acids divided by alignment columns, including gaps. Coverage is the fraction of the complete protein spanned by the alignment. The program uses local Smith–Waterman alignment with BLOSUM62, gap open −11 and extension −1. The shuffled control uses the same human amino-acid composition, but scrambles the ordering using a fixed seed (42). One control is a demonstration, not a statistical test. A different optimal alignment or software version may yield small differences.

Compare your output to the historical 60% result in [Peregrin-Alvarez, Tsoka & Ouzounis (2003), Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC430287/). Record the two identities, both coverages, and pass/fail outcomes. Did the control meet your criteria?

**Conclusion:** the chosen fumarase proteins show extensive sequence similarity consistent with evolutionary common ancestry. This does not show humans descended from modern E. coli, nor how common such similarity is in the genome. This pair was deliberately selected as a positive example.

## 3 — Investigator: ask your own question
Choose a second protein pair, for example bacterial gapA (P0A9B2) and human GAPDH (P04406). Or find your own named pair in UniProt. Download both canonical protein FASTAs, combine into a new file called another.fa (exactly two records), retain the accession IDs, record the retrieval date, then run:
```text
python experiment.py another.fa
```
Write a hypothesis before running. Record data sources, identity, coverage, control and conclusion, including any negative result. Does the evidence support your prediction? A failure to meet this threshold is not proof of no evolutionary relationship.

## Stop here
You have completed an authentic, small computational-biology experiment. No requirement to continue. The [11-pair research benchmark](../v0.4/README.md) and GPU work are optional, separate investigations.
