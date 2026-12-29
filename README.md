# CAZyBERT: Fine-tuning ProteinBERT for enhanced structural homology search of carbohydrate-active enzymes (CAZy)

<p align="center">
    <img src="docs/assets/images/CAZyBERT_abstract.png" alt="CAZyBERT graphical abstract" width="75%">
</p>

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

* Website is hosted at [https://jeffe107.github.io/cazybert-tutorial/](https://jeffe107.github.io/cazybert-tutorial/)

* Please refer to [issues](https://github.com/jeffe107/cazybert-tutorial/issues) for improvements, bugs or suggestions about the tutorial material.

* Any contribution to this tutorial material is highly appreciated :+1:.

## Author

* [Jeferyd Yepes-García](https://jeferydyepes.com/) and Laurent Falquet

## About this website

This website is a step-by-step tutorial to reproduce the methodology developed for fine-tuning ProteinBERT on carbohydrate-active enzyme (CAZy) families (CAZyBERT), evaluating its performance on in-distribution and structural homolog test sets, benchmarking it against alternative approaches, and using CAZyBERT to predict CAZyme families in metagenome-assembled genomes (MAGs).

The website layout and organization are adapted from the [SIB Nextflow training website](https://github.com/sib-swiss/nextflow-training).

## How to host the website locally?

Once you have cloned the repo, you can host it on your local browser. The website is generated with [MkDocs](https://www.mkdocs.org/), with the [Material](https://squidfunk.github.io/mkdocs-material/) theme.

* Clone the repository:
	```bash
	git clone https://github.com/jeffe107/cazybert-tutorial
	```

* Install MkDocs:
	```bash
	pip install mkdocs
	```

* And Material:
	```bash
	pip install mkdocs-material
	```

* Make sure you are in the repository directory and type:
	```bash
	mkdocs serve
	```

The website will be hosted on your local browser at [http://localhost:8000/](http://localhost:8000/).

## How to generate a GitHub page?

The repository includes a GitHub Actions workflow (`.github/workflows/deploy.yml`) that deploys the website to the `gh-pages` branch on every push to `main`. Make sure GitHub Pages is configured to serve from the `gh-pages` branch in the repository settings.

Alternatively, you can deploy manually by running:

```sh
mkdocs gh-deploy
```
