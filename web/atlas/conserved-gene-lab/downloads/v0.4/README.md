# Conserved Gene Laboratory v0.4 — bounded biological replication

## Hypothesis
The fixed 11 metabolic enzyme pairs selected in the 2003 study exhibit substantial local amino-acid identity. Operational criterion: >=55% identity over alignment columns and >=80% span coverage on both proteins. Report every pair, including missing records and failures. This is a retrospective positive benchmark (not a random sample or preregistration). Do not infer a proteome-wide fraction or HGT.

## Collect
Original Table 2: https://pmc.ncbi.nlm.nih.gov/articles/PMC430287/ ; current UniProt accession-specific FASTAs, with species and gene labels checked. Historical bacterial accession replacements use gene/organism matched current records, not an assertion that sequences are identical to 2003. Exact inputs in reference.fa; raw alignments, record headers and source URLs in results.json. Full human precursor proteins retained, no trimming or post-hoc parameter tuning. Retrieval failures are not biological negatives.

## Compare
Executed Smith–Waterman with affine gaps, BLOSUM62, open -11 and extension -1. Identity denominator includes gap columns. Span coverage is aligned start-to-end residues / length. Ten deterministic composition-preserving human sequence shuffles per measured pair using seed 20261203; same thresholds. These are illustrative negative controls, not calibrated BLAST E-values. No GPU timing or claim of exact reproduction of original pipeline. This run supersedes earlier provisional single-pair numbers where discrepant.

## Results
11/11 pairs measured; 11/11 measured pairs meet the operational criterion; 0/110 shuffled comparisons meet it. See inventory.csv for all pairs and discrepancies. No missing rows removed from the denominator of the fixed benchmark.

## Conclusion
The measured positive pairs demonstrate substantial sequence conservation in selected bacterial/human metabolic proteins under this method. This verifies a limited benchmark; it does not establish an unbiased conservation rate, selective enrichment, direct gene transfer, causal architectural principle, or GPU speedup. Full-proteome BLASTP with fixed provenance and gene-level mapping is a separate investigation. The earlier screening software does not calculate alignment identity. Prior reports remain archived. Independent software re-execution and expert review are still required.

## Independent replay
Install Biopython and run `python verify.py` in this directory. The script uses the saved FASTA and repeats the exact shuffle generator; it checks every optimal score and the pass/fail counts. Alternate optimal alignment paths may differ in identity or coverage. The replay script is provided for independent execution and has not yet been run on a physical Python installation in this session. The executed calculations in results.json used a separate JavaScript affine-gap dynamic-programming implementation with score reconstruction on every alignment.
