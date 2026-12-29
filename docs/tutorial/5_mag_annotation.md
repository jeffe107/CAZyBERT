# 5. Predicting CAZyme families in MAGs

Once CAZyBERT has been fine-tuned and its weights (`lignocellulases_weights.pkl`) are available, the model can be used to predict CAZyme families directly from the protein sequences of metagenome-assembled genomes (MAGs). In this last part of the tutorial, we apply CAZyBERT to a set of dereplicated MAGs and compare its family counts with the HMMER and DIAMOND annotations provided by dbCAN3.

!!! tip "Starting data"
    The MAG analysis starts from the dereplicated bins generated in the HiFi metagenomics pipeline. 
    
    - Path to MAGs: `../bins`

All the scripts referenced in this section are located in the `mag_analysis/` directory. Some of them expect to find their input files in the current working directory, so run them from `mag_analysis/` or adapt the paths at the top of each script.

!!! bug "Working directory"
    The commands below assume that you run them from inside the `mag_analysis/` directory. Start with `cd mag_analysis`; this way scripts that read relative paths (such as `dbcan_data.tsv`, `bins_to_remove.txt` or `lignocellulases_weights.pkl`) will find their inputs.

## Assessing MAG quality

First, we assess the quality of the dereplicated bins with CheckM2:

??? terminal "Terminal"
    ```bash title="Terminal"
    ./run_checkm2.sh
    ```

!!! warning "CheckM2 paths"
    `run_checkm2.sh` requires the CheckM2 database. Check [here](https://github.com/chklovski/CheckM2#database) to check how to download it. The version of CheckM2 used for this purpose was **1.0.1**.

CheckM2 creates the `checkm2/` directory with the `quality_report.tsv` file, containing the completeness, contamination and other assembly statistics for each MAG (in this project it is available as `quality_report.tsv` in `mag_analysis/`). In total, 422 MAGs were assessed.

To keep at least mid-quality MAGs, we retain bins with **completeness ≥ 50%** and **contamination ≤ 10%**. The bins that do not satisfy these thresholds are listed in `bins_to_remove.txt`, one bin name per line:

??? terminal "Terminal"
    ```bash title="Terminal"
    awk -F'\t' 'NR>1 && ($2 < 50 || $3 > 10) {print $1}' \
        quality_report.tsv > bins_to_remove.txt
    ```

In this dataset, 124 MAGs were removed and 298 high-quality MAGs were retained.

## Annotating MAGs

Predict genes and annotate the MAG contigs with Prokka:

??? terminal "Terminal"
    ```bash title="Terminal"
    ./run_prokka.sh
    ```

!!! warning "Prokka version"
    The Prokka's version used for this annotation was **1.14.5**.

The resulting Prokka output is organized by MAG, for example `Prokka/<bin>/<bin>.faa` (predicted protein sequences) and `Prokka/<bin>/<bin>.gff` (gene annotations). These files are the input for both dbCAN3 and CAZyBERT.

## Annotating CAZymes

Now, run dbCAN3 on the predicted proteins of every MAG:

??? terminal "Terminal"
    ```bash title="Terminal"
    ./run_dbcan.sh
    ```

!!! warning "dbCAN3 paths and CPUs"
    Update the CAZy database path (`--db_dir`) for your system. Adjust the CPU values if needed.

For each MAG, dbCAN3 writes its results under `Prokka/CAZy/<bin>/`, including the `overview.txt` file with the HMMER and DIAMOND annotations. To work with a single table, the `overview.txt` files of all MAGs are combined into `dbcan_data.tsv`, adding a column named `bin` with the corresponding MAG name:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 merge_dfs.py
    ```

!!! warning "Extra file"
    This script also requires the file `long_sequences_to_remove.txt`.

The file `dbcan_data.tsv` has the columns `Gene ID`, `EC#`, `HMMER`, `dbCAN_sub`, `DIAMOND`, `#ofTools` and `bin`. In this dataset it contains 39,297 gene annotations across 421 MAGs.

## Removing low-quality MAGs

Since some low-quality MAGs were annotated as well, we now remove their genes from the dbCAN3 table. First, we map each bin in `bins_to_remove.txt` to the prefix used in its Prokka gene identifiers. The script reads the first header of each `<bin>/<bin>.faa` file and keeps the chain of characters before the first `_`, which is stored as `header_prefix` in `bins_to_remove_prefixes.csv`:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 remove_lowq_bins.py
    ```

!!! warning "Prokka directory"
    `remove_lowq_bins.py` expects the per-bin Prokka directories (`<bin>/<bin>.faa`) under `PARENT_DIR`.

Using the resulting `bins_to_remove_prefixes.csv`, the script `remove_lowq_genes.py` removes every row of `dbcan_data.tsv` whose `Gene ID` starts with the prefix of a low-quality MAG:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 remove_lowq_genes.py
    ```

This creates `dbcan_data_filtered.tsv`. In this dataset, 27,798 gene annotations across the 298 retained MAGs remain after filtering.

Next, `condense_dbcan.py` parses the HMMER and DIAMOND annotations, removes the coordinate ranges, collapses subfamilies (for example, `GH43_10` into `GH43`), keeps only the 30 target CAZy families, and counts the occurrences per bin, family and tool. The output is `cazy_family_counts_per_bin_filtered.csv`, with columns `bin`, `family`, `tool` and `count`:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 condense_dbcan.py
    ```

## Running CAZyBERT on MAGs

Now we use CAZyBERT to predict a CAZyme family for every protein sequence in the MAGs. The script `run_cazybert.py` loads the fine-tuned weights from `lignocellulases_weights.pkl`, builds the model with the same 31 output classes used during fine-tuning, and processes every `*.faa` file found under `<parent_dir>/*/*`:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 run_cazybert.py ../Prokka
    ```

!!! warning "ProteinBERT environment and model weights"
    The script filters out sequences longer than 510 aa because the model expects sequences up to 510 aa (encoded with length 512).

For each MAG, `run_cazybert.py` encodes the protein sequences, predicts the class probabilities, and writes `<bin>_predictions.csv` in the corresponding Prokka-per-bin directory. The file contains `sequence_id`, `header`, `predicted_class` (the class with the maximum probability) and `confidence` (the maximum probability).

Next, we merge the predictions of all MAGs into a single count table. The script `merge_cazyberts.py` collects all `*_predictions.csv` files, keeps predictions with confidence ≥ 0.9 and belonging to the 30 target CAZy families (excluding `non-cazy` and other classes), and counts families per bin, filling missing bin–family combinations with zero. The output is `cazybert_family_counts_per_bin.csv` with columns `bin`, `family`, `tool` and `count`:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 merge_cazyberts.py
    ```

!!! warning "Prediction directory"
    `merge_cazyberts.py` searches for `*/*_predictions.csv` under `PARENT_DIR` and writes `cazybert_family_counts_per_bin.csv` in the current directory.

Because CAZyBERT was run on all Prokka bins, low-quality MAGs must also be removed from the CAZyBERT counts. The script `filter_cazybert_family_counts.py` uses the bin names in `bins_to_remove_prefixes.csv` to exclude them and writes `cazybert_family_counts_per_bin_filtered.csv`:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 filter_cazybert_family_counts.py
    ```

## Merging dataframes

Finally, we combine the dbCAN3 counts (HMMER and DIAMOND rows from `cazy_family_counts_per_bin_filtered.csv`) with the filtered CAZyBERT counts (`cazybert_family_counts_per_bin_filtered.csv`):

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 merge_dbcan_cazybert.py
    ```

This produces `combined_family_counts_filtered.csv`, which contains the count per bin, family and tool for HMMER, DIAMOND and CAZyBERT.