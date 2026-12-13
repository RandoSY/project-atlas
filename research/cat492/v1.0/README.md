# Seven Million Years and One Amino Acid · v1.0

Randall S. Young · [ORCID](https://orcid.org/0009-0003-1657-0243) · 13 December 2026

[Start the ATLAS capstone](https://randosy.github.io/project-atlas/atlas/cat492/) · [Illustrated article](cat492/story.pdf) · [Education manuscript](cat492/education.pdf) · [Research note](FINDINGS.md)

Open cat492/index.html in a browser after downloading the folder. The offline exhibit includes data, an interactive molecular viewer and editable HTML sources for both papers. This is the consolidated research edition. The ATLAS site branch contains its public exhibit. Use a new directory for future versions and cite the Git commit when reporting results.

## Reproduce or audit

1. Run python history/check_ancient.py and python ancestry/reconstruct.py. The first checks the original range extracts, including the 2010 entry. The second translates all six coding sequences and reconstructs an ancestral estimate. The initial ancestry ZIP is preserved unchanged.
2. history/ contains original partial BGZF ranges (the final compressed block may be incomplete), their indexes, fetch code, transcript coordinates, a UCSC table and the earlier offline viewer. hg19.gz is [ntHumChimpCodingDiff](https://hgdownload.soe.ucsc.edu/goldenPath/hg19/database/ntHumChimpCodingDiff.txt.gz). Run history/measure.py or history/calc.py with the unpacked pH directory as working directory. These require SciPy and Biopython. The latter overlays the two helices. The prior raw distance log is history/results.
3. Extract ATLAS-CAT492-pH.zip to its own directory. Its README documents the 76 models. Run python join.py to reassemble and verify the surface ZIP from two stored parts. Extract separately and follow its README. The .npz file and the APBS inputs preserve maps and permit regeneration of the larger volumetric grids.
4. From cat492/data, python population.py downloads indexed windows from gnomAD 4.1 using curl. Compare the resulting tables and the saved Ensembl VEP JSON. The human variant annotation excerpt includes the original transcript field and zero homozygote count. See FINDINGS.md for exact URLs and limits.
5. Run sha256sum -c SHA256SUMS from this directory before regeneration. Use a separate working copy when recalculating.

## Attribution and limits

The investigator chose questions, requested counterexamples and directed publication. AI assisted in retrieval, coding, analysis, illustration from coordinates and drafting. This archive records analytical decisions and public evidence, excluding private correspondence and local credentials. No independent review, clinical interpretation, enzyme experiment or student outcomes. Original dataset and software terms apply. See the individual source URLs, embedded 3Dmol.js license and paper references.
