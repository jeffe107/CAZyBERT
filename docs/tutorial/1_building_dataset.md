# 1. Building the CAZy dataset

## CAZy database

First, it is necessary to download the CAZy database using [dbCAN3](https://github.com/bcb-unl/run_dbcan).

!!! tip "Path to the CAZy database"
    Path to the CAZy database in the HPC IBU cluster is `/data/projects/p774_MARSD/databases/cazy/CAZyDB.fa`. Replace this path with the corresponding one in your system.

## Selecting CAZy families

Now, we need a list of the families we are aiming at using for fine-tuning:

This is the file `categories.txt` at `project/select_cazy_families`.

Now, we use the script `filter_lignocellulases.sh` to filter the families, to execute:

??? terminal "Terminal"
    ```bash title="Terminal"
    project/select_cazy_families/filter_lignocellulases.sh \
        /data/projects/p774_MARSD/databases/cazy/CAZyDB.fa \
        categories.txt \
        project/select_cazy_families/categories.txt \
        project/select_cazy_families/correct_lignocellulases_subfamilies.fa
    ```

## Reducing redundancy

The file `correct_lignocellulases_subfamilies.fa` contains now only the families we want to use for fine-tuning ProteinBERT. We need now to remove the redundancy since a big proportion of the sequences are almost the same, thus we proceed to cluster using [MMseqs2](https://github.com/soedinglab/MMseqs2):

??? terminal "Terminal"
    ```bash title="Terminal"
    project/cluster_cazy_seqs/run_mmseqs2.sh
    ```

!!! warning "MMseqs2"
    You must have MMseqs2 installed and available in `$PATH`. Version used here: **14.7e284**.

After running MMseqs2, within the folder `project/cluster_cazy_seqs/output_mmseqs2` we will find the representative sequences per cluster in the file `correct_lignocellulases_sub_rep_seq.fasta`. Now, since some families may contain subfamilies which would increase the number of labels for the fine-tuning process, we will collapse these subfamilies into the main family. First, let's convert the fasta file into a csv file with the sequence in one column and the CAZy family on the other:

??? terminal "Terminal"
    ```bash title="Terminal"
    project/collapse_subfamilies/fasta_2_csv.sh ../cluster_cazy_seqs/output_mmseqs2/correct_lignocellulases_sub_rep_seq.fasta corr_ligno_sub_rep.csv
    ```

## Collapsing subfamilies

Now, use the resulting csv file to collapse the subfamilies:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/collapse_subfamilies/collapse_subfamilies.py
    ```

!!! warning "Python"
    Python must be available in `$PATH`. Version used for this project: **Python 3.9.15**

This script will produce as output the file `corr_ligno_sub_rep_clean.csv` inside the folder `project/collapse_subfamilies`.

This is how the sequence length distribution looks like:

??? success "Length distribution"
    <figure markdown align="center">
    ![Sequence length distribution](../assets/images/seq_length.png)
    </figure>

To check the number of sequences per family, this command is useful:

??? terminal "Terminal"
    ```bash title="Terminal"
    awk -F"," 'NR>1 {count[$2]++} END {for (c in count) print c, count[c]}' project/collapse_subfamilies/corr_ligno_sub_rep_clean.csv
    ```

??? abstract "CAZy counts"

    | CAZy Family | Count |
    |------------|-------|
    | GH6  | 265 |
    | GH94 | 418 |
    | GH67 | 122 |
    | GH10 | 915 |
    | GH11 | 98 |
    | GH78 | 1195 |
    | GH8  | 488 |
    | GH30 | 604 |
    | GH9  | 543 |
    | GH12 | 222 |
    | GH51 | 695 |
    | GH42 | 539 |
    | GH43 | 2405 |
    | GH44 | 67 |
    | GH26 | 702 |
    | GH1  | 1738 |
    | GH53 | 250 |
    | GH35 | 775 |
    | GH45 | 77 |
    | GH2  | 3510 |
    | AA1  | 601 |
    | GH3  | 4472 |
    | GH28 | 1343 |
    | AA2  | 104 |
    | GH38 | 1096 |
    | GH29 | 1083 |
    | GH48 | 40 |
    | AA3  | 698 |
    | GH5  | 2606 |
    | GH39 | 1063 |

Or visually:

??? success "CAZy category"
    <figure markdown align="center">
    ![CAZy category barplot](../assets/images/CAZy_category_barplot.png)
    </figure>

## Including Non-CAZy sequences

It is important to test as well the ability of the model to distinguish CAZy-related sequences from non-related ones. Thus, we are going to include non-CAZy sequences in proportion around 1:1 to the entire set of selected CAZy sequences. For this, we will download well annotated sequences for which we are sure they do not correspond to any CAZy family from UniProt. With the following search term we can achieve it:

??? terminal "Terminal"
    ```bash title="Terminal"
    NOT keyword:"Carbohydrate metabolic process" AND reviewed:true AND length:[100 TO 2000]
    ```

!!! tip "Annotation score"
    Only sequences with annotation score of 5 were selected.

Directly within the UniProt [interface](https://www.uniprot.org/uniprotkb?query=NOT+keyword%3A%22Carbohydrate+metabolic+process%22+AND+reviewed%3Atrue+AND+length%3A%5B100+TO+2000%5D&facets=annotation_score%3A5), we can retrieve the sequences in fasta format:

Once downloaded the sequences we get the file:

??? terminal "Terminal"
    ```bash title="Terminal"
    project/non-cazy_seqs/uniprotkb_NOT_keyword_Carbohydrate_meta_2026_02_16.fasta
    ```

Even though we applied strict filters to retrieve the sequences, let's make sure that they do not map to any CAZy family with dbCAN3:

??? terminal "Terminal"
    ```bash title="Terminal"
    run_dbcan project/non-cazy_seqs/uniprotkb_NOT_keyword_Carbohydrate_meta_2026_02_16.fasta \
        protein --hmm_cpu 32 \
        --out_dir output_dbcan \
        --tools {hmmer,diamond} \
        --db_dir /data/projects/p774_MARSD/databases/cazy --tf_cpu 32 \
        --stp_cpu 32 --dia_cpu 32
    ```

!!! warning "dbCAN3"
    dbCAN3 must be installed and available in `$PATH` as `run_dbcan`. The version used for this study was: **4.1.4**.

With the report found in `project/non-cazy_seqs/output_dbcan/overview.txt`, we proceed to remove the sequences annotated in any given family:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/non-cazy_seqs/filter_cazymes.py
    ```

!!! warning "Biopython"
    You need the package Biopython installed in your environment.

To achieve the desired proportion between CAZy and non-CAZy sequences, we need to split this resulting file `proteins_nonCAZy.fasta`:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/non-cazy_seqs/split_non-cazy.py
    ```

We are ready now to merge one of the resulting files (`proteins_nonCAZy_part1.csv`) to the sequences we have obtained from the CAZy database:

??? terminal "Terminal"
    ```bash title="Terminal"
    cd merge_all_seqs/
    awk '(NR == 1) || (FNR > 1)' *.csv > all_seqs_cazy_non.csv
    cd ..
    ```

!!! tip "Merge directory"
    We moved the files `proteins_nonCAZy_part1.csv` and `corr_ligno_sub_rep_clean.csv` to the directory `merge_all_seqs/`.

`all_seqs_cazy_non.csv` is then the file to proceed with the fine-tuning purpose.

## Split data for training, validation and test

It's time then to split the sequences into training, validation, and testing for fine-tuning the model:

??? terminal "Terminal"
    ```bash title="Terminal"
    mkdir project/split_data/training
    python3 project/split_data/split_data.py
    ```

!!! warning "scikit-learn"
    This script requires to count with scikit-learn already installed within the environment.
