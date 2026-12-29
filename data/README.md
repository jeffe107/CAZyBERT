# `data/` Directory Metadata

This directory contains the processed datasets, model predictions, evaluation metrics and figures used in the
CAZyBERT analysis and in the R scripts of [`docs/results.md`](../docs/results.md). All paths referenced in the R
code assume that `data/` is the working directory.

## Files

### Datasets and sequences

| File | Format | Size / dimensions | Description |
| --- | --- | --- | --- |
| `selected_seqs_foldseek_1000.fa` | FASTA | 1,000 sequences | Subset of 1,000 structural homolog sequences retrieved with Foldseek against ESMAtlas-30; headers follow the `seq_<id>\|<CAZy family>` pattern and are used as input for CAZyBERT, CAZyLingua and dbCAN3. |
| `true_labels_test_1000.csv` | CSV | 900 rows × 2 columns | True labels for the standardized 900-sequence test subset used in the comparison with CAZyLingua and classical ML classifiers. Columns: `seq`, `label` (label encodes the sequence ID and the true CAZy family). |

### CAZyBERT test-set predictions

| File | Format | Size / dimensions | Description |
| --- | --- | --- | --- |
| `labels_testset_all.csv` | CSV | 5,567 rows × 1 column | True labels (`label`) for the test sequences classified by CAZyBERT (sequences ≤510 aa). |
| `prob_testset_all.csv` | CSV | 5,567 rows × 31 columns | Default CAZyBERT class probabilities for every test sequence; columns are the 30 CAZy families plus `non-cazy`. |
| `y_test_pred_4_PRcurve_test_all.csv` | CSV | 5,567 rows × 31 columns | Same prediction probabilities as `prob_testset_all.csv` with generic column names `class_0` … `class_30`, prepared for the precision–recall curve script. |
| `most_likely_class_test_all.csv` | CSV | 5,567 rows × 3 columns | Maximum-probability prediction per test sequence. Columns: `sequence_id`, `predicted_class`, `confidence`. |
| `confusion_matrix_test_all.csv` | CSV | 31 × 31 | Confusion matrix for the full test set (11,267 sequences) across the 30 CAZy families and `non-cazy`. |
| `confusion_matrix_test_1000.csv` | CSV | 31 × 31 | Confusion matrix for the 900-sequence test subset across the 30 CAZy families and `non-cazy`. |
| `log_proteinbert_test_all.csv` | CSV | 6 rows × 3 columns | CAZyBERT accuracy by sequence-length bin. Columns: sequence length (`512`, `1024`, `2048`, `4096`, `8192`), number of sequences, accuracy; the final row (`All`) reports the overall accuracy. |

### Baseline and structural-homolog predictions

| File | Format | Size / dimensions | Description |
| --- | --- | --- | --- |
| `cazylingua_test_1000.csv` | CSV | 343 rows × 3 columns | CAZyLingua predictions for the 900-sequence test subset. Columns: `Gene ID`, `Probability`, `CAZyme Family`; sequences absent from the table are treated as `non-cazy` in the analysis. |
| `output_cazylingua_pred_foldseek_1000.csv` | CSV | 139 rows × 3 columns | CAZyLingua predictions for the 1,000 structural homolog sequences. Columns: `Gene ID`, `Probability`, `CAZyme Family`. |
| `most_likely_class_foldseek_1000.csv` | CSV | 1,000 rows × 3 columns | CAZyBERT predictions for the structural homolog sequences. Columns: `sequence_id`, `predicted_class`, `confidence`. |
| `overview_dbcan_foldseek_1000.txt` | TSV | 687 rows × 6 columns | dbCAN3 output for the structural homolog sequences. Columns: `Gene ID`, `EC#`, `HMMER`, `dbCAN_sub`, `DIAMOND`, `#ofTools`. |
| `selected_seqs_foldseek_1000.ecofolddb_annotations.txt` | TSV | 276 rows × 12 columns | EcoFoldDB-annotate output for the structural homolog sequences. Columns: `query`, `target`, `evalue`, `qcov`, `tcov`, `Gene`, `Protein`, `Category`, `Sub-category`, `Pathway/Activity`, `EC`, `KO`. |
| `summary_metrics.csv` | CSV | 4 rows × 5 columns | Performance of classical machine-learning classifiers trained on ProteinBERT global embeddings of the 900-sequence test subset. Columns: `model` (RandomForest, LogisticRegression, MLP, LinearSVM), `accuracy`, `balanced_accuracy`, `f1_weighted`, `f1_macro`. |
| `proteinbert_global_embeddings_test_1000.npz` | NumPy archive | `X`: (900, 15599) float32; `y`: (900,) string | ProteinBERT global embeddings (`X`) and true family labels (`y`) for the 900-sequence test subset. |
| `confusion_matrices.npz` | NumPy archive | 4 arrays of 27 × 27 int64 | Confusion matrices for the classical classifiers stored under keys `LogisticRegression`, `LinearSVM`, `RandomForest` and `MLP`. |

### MAG annotation data

| File | Format | Size / dimensions | Description |
| --- | --- | --- | --- |
| `quality_report.tsv` | TSV | 422 rows × 12 columns | CheckM2 quality report for all assessed MAGs. Columns: `Name`, `Completeness`, `Contamination`, `Completeness_Model_Used`, `Translation_Table_Used`, `Coding_Density`, `Contig_N50`, `Average_Gene_Length`, `Genome_Size`, `GC_Content`, `Total_Coding_Sequences`, `Additional_Notes`. |
| `bins_to_remove.txt` | TXT | 124 lines | Names of MAGs failing the quality thresholds (completeness < 50% or contamination > 10%), one per line. |
| `combined_family_counts_filtered.csv` | CSV | 26,820 rows × 4 columns | CAZyme family counts per retained MAG (298 bins × 30 families × 3 tools). Columns: `bin`, `family`, `tool` (`HMMER`, `DIAMOND`, `cazybert`), `count`. Used as input for the MAG comparison figure. |

### Figures

| File | Format | Description |
| --- | --- | --- |
| `plot_test_results.png` | PNG, 870 × 1026 | Figure 1: CAZyBERT performance on the test set (PR and ROC curves, F1 vs. class frequency, accuracy by sequence length, confidence distributions, UMAP embeddings and classifier comparison). |
| `plot_foldseek_results.png` | PNG, 1250 × 862 | Figure 2: comparison of CAZy family detections across CAZyBERT, CAZyLingua, CAZyFoldDB, HMMER and DIAMOND for structural homolog sequences. |
| `CAZy_category_barplot.png` | PNG, 2400 × 1500 | Distribution of the selected CAZy sequences across functional categories/families. |
| `seq_length.png` | PNG, 1000 × 600 | Sequence length distribution of the curated CAZy dataset. |
| `methodology.png` | PNG, 2752 × 1536 | Overview of the project methodology. |
| `CAZyBERT_abstract.png` | PNG, 1920 × 1080 | Graphical abstract of CAZyBERT. |

## Notes

- Class labels cover 30 CAZy families (`AA1`, `AA2`, `AA3`, `GH1`, `GH2`, `GH3`, `GH5`, `GH6`, `GH8`, `GH9`, `GH10`,
  `GH11`, `GH12`, `GH26`, `GH28`, `GH29`, `GH30`, `GH35`, `GH38`, `GH39`, `GH42`, `GH43`, `GH44`, `GH45`, `GH48`,
  `GH51`, `GH53`, `GH67`, `GH78`, `GH94`) plus `non-cazy`.
- CAZyBERT predictions are limited to sequences of up to 510 amino acids; this is why the prediction tables contain
  5,567 test sequences while the full test set contains 11,267 sequences.
- The figures in this directory are also used by the documentation in [`docs/assets/images/`](../docs/assets/images/).
