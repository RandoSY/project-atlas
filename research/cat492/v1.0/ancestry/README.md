# ATLAS | Reconstructing human–Pan catalase

Open sites.csv and inspect positions 426, 492 and 522. Numbering includes the initial methionine. The inferred protein in ancestor.fasta has 527 positions. X at 522 allows either glycine or arginine. This is an estimate from modern reference sequences, not recovered ancient material.

## Findings

Human and chimpanzee match at 524/527 residues. Chimpanzee and bonobo match throughout. The simplest placement of S426C is on the shared Pan branch and R492H on the human branch. At 522 two histories each cost two changes. An ancestral G can follow an earlier R to G change and then G to R on the human branch. An ancestral R allows independent R to G changes on the gorilla and Pan branches. These are examples of equally economical histories.

## Reproduce

Extract all files together. Run python reconstruct.py with Python 3.8 or newer. No packages or network required. The script checks all translations including stop codons and recreates sites.csv and ancestor.fasta. references.json contains the KEGG gene record URLs, RefSeq protein identifiers as listed, protein and coding DNA used on 2026-12-13. XP identifiers are predictions. Species in order are Homo sapiens, Pan troglodytes, Pan paniscus, Gorilla gorilla gorilla, Pongo abelii and Macaca mulatta.

## Assumptions

Aligned by index given equal lengths and high similarity. Fixed species tree ((((chimpanzee,bonobo),human),gorilla),orangutan),rhesus. Sankoff parsimony counts each substitution equally. The script evaluates all 20 amino acids at the human–Pan node and reports all minimum-cost states. DNA is analyzed separately by base using the same method. Brackets indicate tied bases. The DNA and protein observations come from the same records and are not independent evidence.

Unique minima are not statistical confidence estimates. This analysis does not model ancestral variation, gene-tree discordance, multiple unseen substitutions or rate differences. A reference difference need not be fixed across a species. No enzyme activity, adaptation or clinical effects were tested.
