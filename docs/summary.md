# Summary

## Training

!!! abstract "Training set"
    | Metric | Value |
    |-------|-------|
    | Number of sequences in the CAZy database | 2816770 |
    | Number of sequences belonging to the selected families | 332161 |
    | Number of sequences after clustering at 60% identity | 28734 |
    | Number of non-CAZy sequences downloaded from Uniprot | 59609 |
    | Number of non-CAZy sequences appended for training | 27599 |
    | Total number of sequences for training/validation/testing | 56333 |
    | Number of sequences in training data | 40559 |
    | Number of sequences in validation data | 4508 |
    | Number of CAZy families considered | 30 families + 1 Non-CAZy category |

## Test

!!! abstract "Test set"
    | Metric | Value |
    |-------|-------|
    | Number of sequences in test data | 11267 |
    | Number of sequences in test data for comparison against CAZyLingua and Embeddings + ML | 900 |

## _Structural_ homologs

!!! abstract "Structural homologs"
    | Metric | Value |
    |-------|-------|
    | Number of sequences considered to retrieve PDB structures | 290 |
    | Number of sequences with Uniprot ID mapping | 159 |
    | Number of sequences with PDB structure retrieved from AlphaFoldDB | 147 |
    | Number of sequences/structures in the ESMAtlas-30 database | 36986627 |
    | Number of sequences mapped from downloaded PDB structures with Foldseek | 136991 |
    | Number of sequences subsampled from Foldseek results | 13699 |
    | Number of sequences included in the benchmark against CAZyLingua and dbCAN3 | 1000 |

## MAG analysis

!!! abstract "MAG summary"
    | Metric | Value |
    | --- | --- |
    | Number of bins assessed with CheckM2 | 422 |
    | Quality thresholds applied | Completeness ≥ 50% and contamination ≤ 10% |
    | Number of MAGs removed | 124 |
    | Number of MAGs retained | 298 |
    | Number of gene annotations in `dbcan_data.tsv` | 39,297 |
    | Number of gene annotations retained in `dbcan_data_filtered.tsv` | 27,798 |
    | Number of target CAZy families evaluated | 30 |
    | CAZyBERT confidence threshold | 0.9 |
    | Tools compared in `combined_family_counts_filtered.csv` | HMMER, DIAMOND, CAZyBERT |
    | Number of rows in `combined_family_counts_filtered.csv` | 26,820 |
