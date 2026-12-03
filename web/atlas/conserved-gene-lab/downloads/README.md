# Conserved Gene Laboratory v0.3 — From bacteria to humans
**2026-12-03 · Paper 1 empirical protocol and educational exercise · review release**

## Primary deliverable — conserved protein inventory

[Reference inventory CSV](reference_inventory.csv) · [First independent real-sequence result and reproduction instructions](REFERENCE_VALIDATION.md). Historical v0.3 checkpoint: fumarase was the first measured pair. The subsequent [v0.4 benchmark](https://github.com/RandoSY/circuits-to-genomes/tree/main/research/conserved-gene-lab/v0.4) completed all 11 selected pairs and 110 shuffled controls. The full-proteome investigation and physical GPU benchmark remain pending.

## Research question
What fraction of the representative proteins of E. coli K-12 MG1655 has a detectable human homolog, at what identity and coverage, and which cellular functions are preferentially retained? Modern E. coli is not the ancestor of humans; similarity alone does not establish orthology, transfer, or equivalent function. The computer comparison is a motivating analogy, not evidence of a biological mechanism.

## Start here (Windows PowerShell)
Use Python 3.10+ and NCBI BLAST+ on PATH. Download the complete [v0.2 source](https://github.com/RandoSY/circuits-to-genomes/tree/main/research/conserved-gene-lab/v0.2) and this directory's inventory.py into the same working folder. Preserve both source versions. The v0.2 standard-library CPU and Numba CUDA screening engines are the existing implementations; v0.3 adds the empirical counting protocol and reporting script. Install compatible CUDA 12.x / Numba components for Maxwell sm_52; physical M4000 compatibility is not verified. Use the versioned EBI QfO release 2025_04 files from the official archive if available; the existing downloader uses rolling URLs, so never silently assume the release from a URL alone. Record source URLs, release labels and hashes.
```powershell
python common.py
python cpu.py --limit 100 --top 20 --out cpu100.csv
python validate.py --limit 100 --candidates cpu100.csv --out validated100.csv
python inventory.py --ecoli ecoli.fasta.gz --human human.fasta.gz --limit 100 --hits validated100.csv --out inventory100.json
python inventory.py --self-test
```
Optional GPU comparison on compatible NVIDIA hardware only:
```powershell
python -m pip install numpy numba numba-cuda
nvidia-smi
python gpu.py --limit 100 --top 20 --out gpu100.csv
(Get-FileHash cpu100.csv).Hash -eq (Get-FileHash gpu100.csv).Hash
```
Run the same commands without --limit for the full dataset. Keep both FASTAs fixed, record CPU/GPU model, driver, library versions, and repeat three times; distinguish warm and cold timings. CPU/GPU CSV equality is a correctness gate, not proof of homology. BLASTP is an independent heuristic local alignment reference, not exhaustive Smith–Waterman. No GPU timing claim until physical hardware is tested. A CUDA exact Smith–Waterman implementation is a subsequent extension, not shipped here.

## Capture → Analyze → Publish
Capture: representative reference proteomes, input SHA-256, organism and release, accession/gene metadata, raw screening and validated hit tables, timings. Count accessions as representative proteins, not verified distinct loci; resolve gene mapping and isoforms before making gene-level claims.
Analyze: BLASTP independent of the 3-mer screen; v0.2 validator retains one HSP per pair with E <= 1e-5, identity >=25%, and both coverages >=50%. Count distinct bacterial and human accessions at cumulative 25/40/60/80/90/95/100% identity and both coverages >=80%. Also report broad hits and full-length exact matches separately. The thresholds are operational and do not establish homology alone; 100% identity at 80% coverage is not necessarily full-length identity. Use raw unrounded coverage/identity and exact sequence comparison for definitive unchanged calls; the existing rounded CSV is exploratory.
Publish: archive raw and derived outputs plus hashes, methods and negative results. Report denominators and both directions; never count many-to-many hits as genes. Document BLAST version, parameters, search direction, and cutoff sensitivity.

## Educational sequence (experience before equation)
1. Hand-align two short synthetic proteins. Compare percentage identity with coverage and why a short exact motif can mislead.
2. Calculate sets of overlapping 3-mers and Jaccard intersection / union. Compare with local alignment and identify cases where screening fails.
3. Run CPU and CUDA on identical inputs and check outputs byte-for-byte. Compare median elapsed time and transfer/compilation overhead; simulator is for correctness only.
4. Use BLASTP independently and measure screening recall. Build the cumulative conservation inventory.
5. Investigate candidate protein families (DnaK/Hsp70, GroEL/Hsp60, ATP synthase, catalase). Confirm domain coverage, curated function and taxonomy. No candidate is a measured result yet.
6. For advanced inquiry, annotate bacterial proteins independently using COG categories; compare hit/no-hit against a defined background using Fisher exact tests, odds ratios, intervals, FDR and length/complexity sensitivity. Account for gene-family nonindependence. Add reciprocal and multi-species searches and gene trees; evaluate mitochondrial ancestry, contamination and HGT only with supporting evidence. Compare coding DNA for exceptional hits.
7. Submit a reproducibility report: question, provenance, methods, measured results, uncertainty, limitations and next test.

## Evidence status
The archived v0.2 README records synthetic CPU/simulator tests and the investigator reported 2,065,200 CPU screen comparisons in 2.001 seconds. Neither is a validated full proteome scan. The first real-protein pair was independently aligned in the reference-validation addendum; the later v0.4 benchmark completed all 11 selected pairs; no complete conservation counts, full-proteome BLASTP run or physical GPU speedup are asserted. The new inventory script includes a self-test; independent execution is required. Paper 1 v15 is preserved; the [prospective empirical addendum](https://github.com/RandoSY/circuits-to-genomes/blob/main/papers/01-architectural-economy/EMPIRICAL_REFOCUS_2026-12-03.md) documents the author-approved direction. Do not present the new hypothesis as a finding.

[Atlas exhibit](https://randosy.github.io/project-atlas/atlas/conserved-gene-lab/) · [Research issue #1](https://github.com/RandoSY/circuits-to-genomes/issues/1) · [NCBI BLAST+ guide](https://www.ncbi.nlm.nih.gov/books/NBK279690/) · [EBI reference proteomes](https://www.ebi.ac.uk/reference_proteomes/)
