# CAZyBERT for Enhanced Structural Homology Search of CAZymes

<p align="center">
    <img src="docs/assets/images/CAZyBERT_abstract.png" alt="CAZyBERT graphical abstract" width="75%">
</p>

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Documentation](https://img.shields.io/badge/Documentation-CAZyBERT%20tutorial-blue)](https://jeffe107.github.io/CAZyBERT/)
[![Open in molab](https://molab.marimo.io/molab-shield.svg)](https://molab.marimo.io/notebooks/nb_2RsaEmFXPHf9wLQVdSu95z/app)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25825901.svg)](https://doi.org/10.5281/zenodo.25825901)

CAZyBERT is a fine-tuned version of [ProteinBERT](https://github.com/nadavbra/protein_bert) trained to classify protein sequences into 30 carbohydrate-active enzyme (CAZy) families involved in lignocellulose degradation, plus a `non-cazy` class. This repository contains the complete project material: the step-by-step documentation to reproduce the methodology, the datasets and result files used for evaluation and figure generation, the fine-tuned model weights, and the marimo application used to classify new sequences.

## Quick links

| Resource | Location |
| --- | --- |
| Documentation website | [https://jeffe107.github.io/CAZyBERT/](https://jeffe107.github.io/cazybert-tutorial/) |
| Online classification app | [CAZyBERT on marimo](https://molab.marimo.io/notebooks/nb_2RsaEmFXPHf9wLQVdSu95z/app) |
| Data and result files | [`data/`](data/) (see [`data/README.md`](data/README.md)) |
| Fine-tuned model weights | [`lignocellulases_weights_copy.pkl`](lignocellulases_weights_copy.pkl) |
| Data & Scripts | [`Zenodo: 25825901`](https://doi.org/10.5281/zenodo.25825901) |

## Data

To follow this tutorial entirely, you will need to download the data deposited on Zenodo under the identifier: [25825901](https://doi.org/10.5281/zenodo.25825901)

Similarly, to reproduce the figures this repository contains the curated set of files at [`data/`](data/). These files are required by the `R` code chunks in the documentation.

## Online classification application

The fine-tuned model is available as a public marimo notebook at
**<https://molab.marimo.io/notebooks/nb_2RsaEmFXPHf9wLQVdSu95z/app>**. No installation is required.

1. Upload a FASTA file (`.fasta` or `.fa`) with the sequences to classify.
2. The application predicts a CAZy family and a confidence score for each sequence.
3. Results are shown as a summary plot of predicted families and their confidence distributions, and can be
   downloaded as a CSV file.

Constraints of the online application:

- Sequences longer than 510 amino acids are filtered out automatically.
- The application is hosted on the free tier of marimo, so please upload no more than 1,000 sequences per run.

## Authors

- [Jeferyd Yepes-García](https://jeferydyepes.com/)
- [Laurent Falquet](https://www.unifr.ch/bio/en/groups/falquet/)

## Citation

If you find CAZyBERT or this material useful, please cite:

> Yepes-García, J.; Falquet, L. *CAZyBERT for Enhanced Structural Homology Search of CAZymes.* bioRxiv 2026.
