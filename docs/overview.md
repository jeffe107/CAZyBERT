# Data & Scripts

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25825901.svg)](https://doi.org/10.5281/zenodo.25825901)

!!! warning "Download the input data"
    Before running all the commands going through this protocol, you need to download the data and scripts from Zenodo under identifier [25825901](https://doi.org/10.5281/zenodo.25825901).

## Software

All the software needed in this tutorial must be available in your environment or loaded through your HPC module system. The main tools and versions used in this project are:

| Tool / package | Version | Purpose |
| --- | --- | --- |
| [dbCAN3](https://github.com/bcb-unl/run_dbcan) | 4.1.4 | CAZy database retrieval and CAZyme annotation (HMMER and DIAMOND) |
| [MMseqs2](https://github.com/soedinglab/MMseqs2) | 14.7e284 | Sequence clustering at 60% identity |
| Python | 3.9.15 | Data processing and MAG analysis scripts |
| [ProteinBERT](https://github.com/nadavbra/protein_bert) | 1.0.0 | Base model, fine-tuning, prediction and embedding extraction |
| [ProtT5](https://github.com/agemagician/ProtTrans) | prot_t5_xl_half_uniref50-enc | Embeddings for CAZyLingua |
| [Foldseek](https://github.com/steineggerlab/foldseek) | 10.941cd33 | Structural homology searches against ESMAtlas-30 |
| [EcoFoldDB](https://github.com/timghaly/EcoFoldDB) | 2.1.0 | EcoFoldDB-annotate benchmark |
| [Prokka](https://github.com/tseemann/prokka) | 1.14.5 | Gene prediction and annotation of MAGs |
| [CheckM2](https://github.com/chklovski/CheckM2) | 1.0.1 | MAG quality assessment |

## Figures

This tutorial provides the code to reproduce the figures used for the analysis in the paper. They are obtained using `R`, and it requires files and data derived from the rest of the analysis. These files are found in the Zenodo repository as the folder `data/`, download it and use it as working directory in your `R` session.

The content of this folder is as follows:

??? abstract "Data folder contents"
    ```console title="data/"
    .
    ├── bins_to_remove.txt
    ├── CAZyBERT_abstract.png
    ├── CAZy_category_barplot.png
    ├── cazylingua_test_1000.csv
    ├── combined_family_counts_filtered.csv
    ├── confusion_matrices.npz
    ├── confusion_matrix_test_1000.csv
    ├── confusion_matrix_test_all.csv
    ├── labels_testset_all.csv
    ├── log_proteinbert_test_all.csv
    ├── methodology.png
    ├── most_likely_class_foldseek_1000.csv
    ├── most_likely_class_test_all.csv
    ├── output_cazylingua_pred_foldseek_1000.csv
    ├── overview_dbcan_foldseek_1000.txt
    ├── plot_foldseek_results.png
    ├── plot_test_results.png
    ├── prob_testset_all.csv
    ├── proteinbert_global_embeddings_test_1000.npz
    ├── quality_report.tsv
    ├── selected_seqs_foldseek_1000.ecofolddb_annotations.txt
    ├── selected_seqs_foldseek_1000.fa
    ├── seq_length.png
    ├── summary_metrics.csv
    ├── true_labels_test_1000.csv
    └── y_test_pred_4_PRcurve_test_all.csv
    ```