---
title: CAZyBERT for Enhanced Structural Homology Search of CAZymes
description: Welcome to CAZyBERT.
hide:
  - toc
  - footer
---

# CAZyBERT for Enhanced Structural Homology Search of CAZymes

<div class="grid cards" markdown>

-   :material-book-open-variant:{ .lg .middle } __CAZyBERT__

    ---

    **Welcome to CAZyBERT!**

    This tutorial walks through the CAZyBERT workflow, from building the CAZy dataset to fine-tuning ProteinBERT, benchmarking CAZyBERT, and predicting CAZyme families in metagenome-assembled genomes (MAGs).

    <p align="center">
    <img src="assets/images/CAZyBERT_logo.png" alt="CAZyBERT logo" width="35%">
    </p>

    ??? courses "Paper citation"

        If you find CAZyBERT and/or this material useful, please cite:

        - Yepes-García,  J.; Falquet,  L. CAZyBERT for Enhanced Structural Homology Search of CAZymes. bioRxiv.org 2026. [https://doi.org/](https://doi.org/)

-   :material-information-outline:{ .lg .middle } __Additional information__

    ---

    ??? warning "Software and data"

        Before starting, check the [overview](overview.md) page for the required data and scripts.

    ??? terminal "Step by step"

        We provide every command to execute the scripts, along with the input data and expected output.

    ??? learning "Tutorial workflow"

        The tutorial follows the project methodology in five stages: dataset construction, CAZyBERT fine-tuning, structural homolog retrieval, testing and benchmarking, and MAG annotation with CAZyBERT and dbCAN3.

    ??? people "Developers"

        - [Jeferyd Yepes-García](https://jeferydyepes.com/) [:custom-orcid:](https://orcid.org/0000-0002-3278-3332) [:simple-github:](https://github.com/jeffe107)

        - [Laurent Falquet](https://www.unifr.ch/bio/en/groups/falquet/) [:custom-orcid:](https://orcid.org/0000-0001-8102-7579)

    ??? licensing "Open-source license and contribution policy"

        This tutorial material is developed and maintained by [BUGFri](https://www.unifr.ch/bio/en/groups/falquet/) and released under an open-source license ([CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)) for the benefit of the community.

    ??? catalog "Contribute to the tutorial"

        We welcome improvements, fixes and bug reports from the community. Please refer to the [GitHub issue section](https://github.com/jeffe107/CAZyBERT/issues), where you can report issues or propose changes. See the `README.md` in the repository for more details.

</div>

## Online application

The fine-tuned CAZyBERT model is available as a public marimo application, accessible to anyone without installation:

<p align="center" markdown>
[:material-rocket-launch: **Launch the CAZyBERT online application**](https://molab.marimo.io/notebooks/nb_2RsaEmFXPHf9wLQVdSu95z/app){ .md-button .md-button--primary target="_blank" rel="noopener" }
</p>

To use it, upload a FASTA file (`.fasta` or `.fa`) with the protein sequences to classify. The application predicts a CAZy family and a confidence score for each sequence, displays a summary plot of the predicted families and their
confidence distributions, and provides a downloadable CSV file with the results.

!!! warning "Application constraints"
    - Sequences longer than **510 amino acids** are filtered out automatically.
    - The application is hosted on the free tier of marimo, so please upload **no more than 1,000 sequences per run**.

## Graphical abstract

<figure markdown align="center">
  ![CAZyBERT graphical abstract](assets/images/CAZyBERT_abstract.png)
</figure>

## Abstract

<p style='text-align: justify;'>Thirty CAZy families involved in lignocellulose decomposition were selected from the CAZy database, yielding 332,161 sequences that were clustered at 60% identity with MMseqs2, resulting in 28,734 non-redundant representatives. To enable binary discrimination, 27,599 non-CAZy sequences were retrieved from UniProtKB (reviewed entries, annotation score 5, 100–2,000 aa, excluding carbohydrate metabolism annotations) and confirmed as non-CAZy by dbCAN3. The combined dataset of 56,333 sequences was split into training (40,559), validation (4,508), and test (11,267) sets using stratified sampling. ProteinBERT was fine-tuned (CAZyBERT) by retraining its classification layer on this 31-class problem (30 families + Non-CAZy). Performance was evaluated on the held-out test set, and global sequence representations (embeddings) were extracted from the base ProteinBERT for a standardized 900-sequence subset to train four classical machine learning classifiers, namely, Logistic Regression, Linear Support Vector Machine, Random Forest, and Multi-Layer Perceptron, whose performance was compared against CAZyBERT and CAZyLingua. Additionally, 147 AlphaFold structures were queried against ESMAtlas-30 using Foldseek to retrieve 1,000 structural homologs for a structure-informed benchmark, in which CAZyBERT, CAZyLingua and CAZyFoldDB-annotate were compared alongside dbCAN3 (HMMER and DIAMOND). Finally, CAZyBERT was applied to metagenome-assembled genomes (MAGs) to predict CAZyme family distributions and compare its predictions with dbCAN3.</p>

## Workflow overview

The methodology combines the construction of a curated CAZy sequence dataset, fine-tuning of ProteinBERT, evaluation on both in-distribution and structure-informed test sets, benchmarking against alternative CAZyme annotation approaches, and application of the resulting model to MAGs.

### Tutorial workflow

The step-by-step tutorial is organized in five main stages:

1. [**Building the CAZy dataset**](tutorial/1_building_dataset.md): download the CAZy database, select thirty lignocellulose-degrading CAZy families, reduce redundancy with MMseqs2, collapse subfamilies, add non-CAZy sequences from UniProtKB, and split the dataset into training, validation and test sets.
2. [**Fine-tuning ProteinBERT**](tutorial/2_finetuning_cazybert.md): retrain the classification layer of ProteinBERT on the 31-class problem and save the model weights as `lignocellulases_weights.pkl`.
3. [**Additional test data and structural homologs**](tutorial/3_structural_homologs.md): select CAZy sequences, map GenBank IDs to UniProt IDs, download AlphaFoldDB structures, query ESMAtlas-30 with Foldseek, and build a structural homolog benchmark.
4. [**Testing and benchmarking CAZyBERT**](tutorial/4_testing_benchmarking.md): evaluate CAZyBERT on the test data, extract global embeddings for classical machine learning classifiers, test CAZyLingua, and compare CAZyBERT with CAZyLingua, EcoFoldDB-annotate, CAZyFoldDB-annotate and dbCAN3 on structural homologs.
5. [**Predicting CAZyme families in MAGs**](tutorial/5_mag_annotation.md): assess MAG quality with CheckM2, annotate genes with Prokka, run dbCAN3 and CAZyBERT, remove low-quality MAGs, merge family counts by tool, and generate the final comparison plot.

### Results

**The code to reproduce the figures and perform the analysis is provided in the [results](results.md) section, along with the required input data and files.**