# 3. Additional test data and structural homologs

## Additional test data

In order to test if the model is able to capture the variability given by the evolutionary diversity found with structural homologs, we used the predicted structures of a subset of sequences belonging to all the families considered initially. With this subset, we queried the ESMAtlas-30 database (an open atlas of 37 million high-confidence predicted metagenomic protein structures) using Foldseek.

### Subset initially CAZy data

The sequences in the CAZy database include an accession number to the GenBank protein database found in the header of the fasta file. We need to extract these IDs to map them to Uniprot IDs as AlphaFoldDB uses Uniprot IDs rather than GenBank protein IDs. Let's extract first those headers into a csv file containing also the CAZy family to which they belong:

??? terminal "Terminal"
    ```bash title="Terminal"
    project/subset_cazy_seqs/subset_seqs.sh
    ```

This script creates the file `ids_family.csv` within the directory `subset_cazy_seqs` for all the sequences in the selected CAZy data.

Now, we are going to select 1% of the original sequences to retrieve the PDB structures. We selected this value given that Foldseek provides 1000 sequences per PDB queried.

??? terminal "Terminal"
    ```bash title="Terminal"
    project/subset_cazy_seqs/select_seqs_cazy.py
    ```

!!! warning "scikit-learn"
    This script requires to count with scikit-learn already installed within the environment.

During the split of the data, the family GH48 is not included. Therefore we add manually random entries for this family in the resulting `selected_ids_family.csv` file. We appended these two entries:

!!! abstract "Special entries"
    | Sequence_ID   | CAZy_family  |
    | -----------   | -----------  |
    | AGO64682.1    | GH48         |
    | AMK48585.1    | GH48         |

### Mapping GenBank's IDs to Uniprot IDs

With this, we have the GenBank protein IDs to be mapped to Uniprot IDs:

??? terminal "Terminal"
    ```bash title="Terminal"
    project/mapping_genbank_uniprot/map_genbank_ids_uniprot.sh ../subset_cazy_seqs/selected_ids_family.csv genbank_uniprot.tsv
    ```

#### Organizing resulting file

Now, let's organize the resulting file to trace the CAZy family they belong to and to see for which GenBank protein ID, the Uniprot ID couldn't be mapped:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/mapping_genbank_uniprot/organize_ids_results.py ../subset_cazy_seqs/selected_ids_family.csv genbank_uniprot.tsv organized_genbank_uniprot.tsv
    ```

### Download PDB structures from AlphaFoldDB

As a result, the file `organized_genbank_uniprot.tsv` within `mapping_genbank_uniprot/` contains all the necessary information about the selected sequences to retrieve the PDB structures from AlphaFoldDB. Let's download them then:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/download_pdbs/download_pdbs.py ../mapping_genbank_uniprot/organized_genbank_uniprot.tsv pdbs
    ```

This script also creates the file `id_mapping_with_pdb.tsv` in `mapping_genbank_uniprot` to review the downloaded PDB files, and to summarize these results, it is possible to execute this script:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/download_pdbs/check_downloaded_pdbs.py id_mapping_with_pdb.tsv
    ```

The output will look like this:

??? abstract "Mapped IDs"
    | CAZy Family | Total IDs | UniProt Found | PDB Found | PDB Missing | PDB Success Rate |
    |------------|-----------|---------------|-----------|-------------|------------------|
    | AA1  | 6  | 6  | 6  | 0 | 100.0% |
    | AA2  | 1  | 0  | 0  | 0 | 0.0% |
    | AA3  | 7  | 6  | 6  | 0 | 100.0% |
    | GH1  | 17 | 10 | 8  | 2 | 80.0% |
    | GH10 | 9  | 2  | 2  | 0 | 100.0% |
    | GH11 | 1  | 1  | 1  | 0 | 100.0% |
    | GH12 | 2  | 2  | 2  | 0 | 100.0% |
    | GH2  | 35 | 20 | 19 | 1 | 95.0% |
    | GH26 | 7  | 2  | 1  | 1 | 50.0% |
    | GH28 | 14 | 6  | 6  | 0 | 100.0% |
    | GH29 | 11 | 6  | 5  | 1 | 83.3% |
    | GH3  | 45 | 22 | 18 | 4 | 81.8% |
    | GH30 | 6  | 4  | 3  | 1 | 75.0% |
    | GH35 | 8  | 4  | 3  | 1 | 75.0% |
    | GH38 | 11 | 7  | 6  | 1 | 85.7% |
    | GH39 | 11 | 4  | 4  | 0 | 100.0% |
    | GH42 | 5  | 3  | 3  | 0 | 100.0% |
    | GH43 | 24 | 15 | 13 | 2 | 86.7% |
    | GH44 | 1  | 1  | 1  | 0 | 100.0% |
    | GH45 | 1  | 1  | 1  | 0 | 100.0% |
    | GH48 | 2  | 1  | 1  | 0 | 100.0% |
    | GH5  | 26 | 14 | 14 | 0 | 100.0% |
    | GH51 | 7  | 4  | 2  | 2 | 50.0% |
    | GH53 | 3  | 3  | 3  | 0 | 100.0% |
    | GH6  | 3  | 0  | 0  | 0 | 0.0% |
    | GH67 | 1  | 1  | 1  | 0 | 100.0% |
    | GH78 | 12 | 6  | 5  | 1 | 83.3% |
    | GH8  | 5  | 3  | 3  | 0 | 100.0% |
    | GH9  | 5  | 5  | 5  | 0 | 100.0% |
    | GH94 | 4  | 3  | 3  | 0 | 100.0% |
    | **TOTAL** | **290** | **159** | **147** | **12** | **89.5%** |

### Querying the ESM-Atlas30 database

In order to retrieve structural homologs of the selected sequences belonging to lignocellulose CAZy families, we first need to install Foldseek following the instructions found [here](https://github.com/steineggerlab/foldseek?tab=readme-ov-file#installation). Once installed, we need to download the ESM-Atlas30 database and index it afterwards:

??? terminal "Terminal"
    ```bash title="Terminal"
    foldseek databases ESMAtlas30 esmatlas tmp
    foldseek createindex esmatlas tmp
    ```

With this, we are ready to execute the query using the downloaded PDB structures:

!!! tip "Path to the ESM-Atlas30 database"
    Path to the ESM-Atlas30 database in the HPC IBU cluster is:

    - `/data/projects/p774_MARSD/databases/esmatlas30/esmatlas`

    Replace this path with the corresponding one in your system.

??? terminal "Terminal"
    ```bash title="Terminal"
    project/query_esmatlas/run_foldseek.sh ../download_pdbs/pdbs /data/projects/p774_MARSD/databases/esmatlas30/esmatlas results_foldseek
    ```

This script is going to perform the query, providing in the folder `alignments` the direct output from foldseek, whilst within `sequences` only the target sequences that were mapped by the queried PDB structure will be stored.

As standard output, it will report the number of structures processed, as well as where to find the output files.

!!! abstract "Metrics"
    | Metric           | Value |
    |------------------|-------|
    | Total processed  | 147   |
    | Successful       | 0     |
    | Failed           | 0     |

At this point, we have a file with around 1000 aligned sequences per PDB structure. Thus, we need to merge all of this information into a single file:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/query_esmatlas/merge_sequences.py results_foldseek/sequences/ merged_esm_seq.csv
    ```

However, we can include also the information concerning GenBank protein ID and CAZy family:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/query_esmatlas/consolidate_results.py merged_esm_seq.csv ../download_pdbs/id_mapping_with_pdb.tsv consolidated_esm_results.csv
    ```

Now, as mentioned previously, per PDB structure queried, Foldseek returns 1000 sequences. This means that roughly we count with 140.000 sequences! We will subset only 10% of these sequences to perform the prediction with CAZyBERT.

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/query_esmatlas/subset_seqs.py
    ```

This script will create the file `selected_seqs_foldseek.csv` with the sequences on which the prediction will be made. Before using them as input for ProteinBERT, we need to convert them into fasta format:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/query_esmatlas/csv_2_fasta.py selected_seqs_foldseek.csv selected_seqs_foldseek.fa
    ```

!!! warning "scikit-learn"
    This script requires to count with scikit-learn already installed within the environment.

The resulting `selected_seqs_foldseek.fa` file can be directly used as input for CAZyBERT.
