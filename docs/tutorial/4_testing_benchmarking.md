# 4. Testing and benchmarking CAZyBERT

## Testing CAZyBERT

After having stored the weights of CAZyBERT, we can use it now to evaluate its performance with the test data (`/split_data_finetuning/training/lignocellulases.test.csv`) using the functions `evaluate_by_len()` and `predict()` featured by the model. It is important to notice that the `predict()` function can take only sequences up to 510 aa, and hence we have to filter out the test data before calling it:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/testing_ftproteinbert/predict_eval_test_proteinbert.py
    ```

!!! warning "ProteinBERT environment"
    This script should be run within the environment created for ProteinBERT.

This script is going to create the files `labels_testset_all.csv`, `y_test_pred_4_PRcurve_test_all.csv` and `confusion_matrix_test_all.csv`, that we are going to need for downstream analysis. We are going to create also the file `most_likely_class_test_all.csv`, along with the file `prob_testset_all.csv` to find out the predicted families:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/testing_ftproteinbert/organize_pred_out_proteinbert.py
    ```

We keep the standard output of the console as `log_proteinbert_test_all.csv`.

With the aim of setting a baseline for a comparison across models and strategies (see below), we will evaluate the performance over the reduced test dataset (`project/extract_embeddings/sub_test_1000.csv`). A filter for sequences longer than 1024 aa is applied (line 61 of the script `predict_eval_test_proteinbert.py`).

## Extracting embeddings

It is also possible to extract the embeddings (local or global representations) from ProteinBERT to train simpler machine learning classifiers. In this case we are going to use the global representation as we are predicting overall enzyme properties; this global representation is a vector of dimensions (N, 15599), where N is the number of sequences. Considering this dimensionality, we are going to use only a subset of the test data to extract the embeddings and train different ML models:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/extract_embeddings/split_testdata.py
    ```

We will also need them in fasta format:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/extract_embeddings/csv_2_fasta.py sub_test_1000.csv sub_test_1000.fa
    ```

Now, we are ready to extract the embeddings. We will apply a filter for sequences longer than 1024 aa, reducing the number of sequences to 900:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/extract_embeddings/get_embeddings.py
    ```

### Training Machine Learning models

This will save the embeddings as a Numpy array `proteinbert_global_embeddings_test_1000.npz` to proceed to train different machine learning models, including Logistic Regression, Linear Single Vector Machine, Random Forest and Multi-Layer Perceptron:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/extract_embeddings/train_classifiers_with_embeddings.py
    ```

!!! warning "scikit-learn default parameters"
    These models are trained with default parameters provided by the package [scikit-learn](https://scikit-learn.org/stable/index.html).

The models, along with the metrics will be stored within:

-  `project/extract_embeddings/saved_models`
- `project/extract_embeddings/saved_metrics`. 

With these files, we will proceed afterwards to check models performance.

### Plotting embeddings

We can also plot the embeddings through different dimensionality reduction techniques such as UMAP, PCA or PCoA (only for selected families):

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/extract_embeddings/plot_embeddings.py
    ```

## Testing CAZyLingua

[CAZyLingua](https://link.springer.com/article/10.1186/s12859-025-06286-y) represents a relevant alternative to fine-tune ProteinBERT for CAZy family prediction. This model uses a two-step classification, where it performs first a binary discrimination between non-CAZy and CAZy sequences to use these former to perform the classification among the entire CAZy database. However, this strategy relies on the embeddings obtained through [ProtT5](https://ieeexplore.ieee.org/document/9477085), meaning that we need to obtain these embeddings in our own.

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/protT5/get_protT5_embeddings.py
    ```

!!! warning "ProtT5 environment"
    You must be within the environment for ProtT5, please follow the [instructions](https://github.com/agemagician/ProtTrans?tab=readme-ov-file#install). This model is demanding in terms of memory, please make sure that you have sufficient computational resources available.

Through this script, we will obtain the embeddings that can directly upload to the [CAZyLingua server](https://molab.marimo.io/notebooks/nb_h6JybWg4GGTZUvE1XUPhQG/app) and perform the prediction. The output from the server is saved as `cazylingua_test_1000.csv`.

We will need also the true labels to perform the analysis:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/protT5/get_true_labels.py
    ```

It will produce the file `true_labels_test_1000.csv`.

## Benchmarking on _structural_ homologs (Foldseek)

To end up with our analysis of CAZyBERT performance, we are going to use the _structural_ homologs found by Foldseek after mapping against the ESMAtlas-30 database. We are going to use only a portion of these sequences mainly given by the high computational demands ProtT5 exhibits (this is required to include CAZyLingua in the comparison). Let's subset then the foldseek sequences:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/benchmarking/select_foldseek_1000.py
    ```

With the resulting `selected_seqs_foldseek_1000.fa`, we can proceed to perform the prediction with CAZyLingua, CAZyBERT, EcoFoldDB-annotate, CAZyFoldDB-annotate and dbCAN3.

### CAZyLingua

We need again the embeddings from ProtT5 to perform the predictions with CAZyLingua:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/benchmarking/get_embeddings_protT5.py
    ```

The resulting `embeddings_for_cazylingua_foldseek_1000.h5` is used to perform the prediction on the CAZyLingua server to obtain `output_cazylingua_pred_foldseek_1000.csv`.

### CAZyBERT

With CAZyBERT we are going to carry out the prediction over the 1000 sequences, and then generate the file with the maximum probability per family for each sequence:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/benchmarking/predict_proteinbert.py
    python3 project/benchmarking/organize_pred_out_proteinbert.py
    ```

`most_likely_class_foldseek_1000.csv` will be used for the downstream analysis.

### EcoFoldDB-annotate

EcoFoldDB-annotate is the accompanying pipeline of EcoFoldDB, relying on Foldseek with the ProstT5 protein language model for rapid structural homology searching directly from sequence data. EcoFoldDB is a curated database of protein structures curated for ecologically relevant microbial traits, and although not properly targeting carbohydrate metabolism, it represents an interesting alternative as it encompasses 113 complex carbohydrate degradation structures. First, we need to clone the repository with the database and its pipeline:

??? terminal "Terminal"
    ```bash title="Terminal"
    git clone https://github.com/timghaly/EcoFoldDB
    mv EcoFoldDB project/ecofolddb/
    ```

!!! warning "Foldseek environment"
    To use EcoFoldDB-annotate, it is required to have installed Foldseek or activate the environment where it is available. Then follow the instructions in the [repository](https://github.com/timghaly/EcoFoldDB) to finish the setup.

Once ready, we can perform the classification using the pipeline:

??? terminal "Terminal"
    ```bash title="Terminal"
    cd project/ecofolddb/EcoFoldDB
    ./EcoFoldDB-annotate.sh --EcoFoldDB EcoFoldDB_v2.0 --ProstT5_dir ProstT5_dir --gpu 1 ../../query_esmatlas/selected_seqs_foldseek_1000.fa
    cd -
    ```

!!! note "GPU flag"
    This is the case when there are available GPUs, otherwise the corresponding `--gpu` flag should be 0.

It is going to create the folder `EcoFoldDB_annotate`, where the file `selected_seqs_foldseek_1000.ecofolddb_annotations.txt` contains the annotations to process the results.

Now, as this pipeline does not provide CAZy families directly, we have to extract the Uniprot ID from the `target` column in the output file and then query UniprotKB through the API:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/ecofolddb/extract_query_uniprot.py
    ```

These scripts create `uniprot_cazy_results.tsv` and `proteins_with_cazy.tsv` to verify the corresponding CAZy family to the Uniprot IDs found. However, it is possible that some other families not considered as part of our search space appear, and we need to remove them. This is the case of CBM specifically:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/ecofolddb/remove_cbms.py
    ```

Further, we need the initial query sequences names with the corresponding CAZy family to analyze the results:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/ecofolddb/mapping_query_cazy.py
    ```

The file `query_with_cazy.tsv` is created. Nonetheless, it is possible that some sequences don't get the CAZy family, although annotated by EcoFoldDB-annotate. Hence, we need first to subset the original fasta file with these sequences:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/ecofolddb/get_subset_fasta_no_cazy.py
    ```

We obtain then these sequences as `sequences_without_cazy.fasta` over which we can run dbCAN3:

??? terminal "Terminal"
    ```bash title="Terminal"
    run_dbcan project/ecofolddb/sequences_without_cazy.fasta \
        protein --hmm_cpu 32 \
        --out_dir project/ecofolddb/output_dbcan \
        --tools {hmmer,diamond} \
        --db_dir /data/projects/p774_MARSD/databases/cazy --tf_cpu 32 \
        --stp_cpu 32 --dia_cpu 32
    ```

The annotations will be in `project/ecofolddb/output_dbcan`.

Now, for this case we are going to take only the annotation made by HMMER as the main classification for these sequences, and we are going to merge them with the ones that we already know the family:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/ecofolddb/merge_queries.py
    ```

The final file `query_with_combined_cazy_ecofolddb.tsv` will be used for the comparison.

!!! warning "Missing CAZy families"
    There might be cases where even if the Uniprot ID should retrieve a CAZy family, these don't appear in the mapping resulting file. So, please double-check the final file regarding missing CAZy families.

### CAZyFoldDB-annotate

Since EcoFoldDB-annotate relies on a curated database with a wide scope, we are going to modify it in order to adapt it to predict only CAZy families. For this, we are going to download protein structures from [CAZyme3D](https://pro.unl.edu/CAZyme3D/) only for the families that we are studying in this work:

??? terminal "Terminal"
    ```bash title="Terminal"
    project/cazyfolddb/download_cazy3d_lignocellulose.sh
    ```

This is going to download only structures of representative sequences (non-redundant CAZyDB) and they will be organized by family within `project/cazyfolddb/cazyme3D_structures`. After this, we need to create the file `EcoFoldDB_descriptions.txt` to bypass the EcoFoldDB-annotate pipeline, and organize the protein structures to index them with Foldseek:

??? terminal "Terminal"
    ```bash title="Terminal"
    mkdir -p project/cazyfolddb/EcoFoldDB
    project/cazyfolddb/create_ecofold_cazy.sh \
        project/cazyfolddb/cazyme3D_structures \
        project/cazyfolddb/EcoFoldDB/EcoFoldDB_descriptions.txt \
        project/cazyfolddb/cazyme3D_flat
    ```

Now, we are ready to index the database using symlinks found in `cazyme3D_flat`:

??? terminal "Terminal"
    ```bash title="Terminal"
    foldseek createdb project/cazyfolddb/cazyme3D_flat/ project/cazyfolddb/EcoFoldDB/EcoFoldDB
    ```

We will need then the script of EcoFoldDB-annotate to run it now with our custom CAZy database:

??? terminal "Terminal"
    ```bash title="Terminal"
    cp project/ecofolddb/EcoFoldDB/EcoFoldDB-annotate.sh project/cazyfolddb/EcoFoldDB-annotate.sh
    ./EcoFoldDB-annotate.sh \
        --EcoFoldDB project/cazyfolddb/EcoFoldDB \
        --ProstT5_dir ProstT5_dir \
        --gpu 1 -e 0.01 \
        project/query_esmatlas/selected_seqs_foldseek_1000.fa
    ```

!!! warning "ProstT5 locally available"
    Remember that this pipeline requires to have ProstT5 locally available, and that it can be downloaded through Foldseek like [this](https://github.com/timghaly/EcoFoldDB#:~:text=foldseek%20databases%20ProstT5%20ProstT5_dir%20tmp%20%2D%2Dremove%2Dtmp%2Dfiles%201).

Once finished, the file to analyze the results will be:

- `project/cazyfolddb/EcoFoldDB_annotate/selected_seqs_foldseek_1000.ecofolddb_annotations.txt`.

### dbCAN3

We are going to use dbCAN3 to count with a control tool for the predictions:

??? terminal "Terminal"
    ```bash title="Terminal"
    run_dbcan project/benchmarking/selected_seqs_foldseek_1000.fa \
        protein --hmm_cpu 32 \
        --out_dir dbcan_prediction_foldseek \
        --tools {hmmer,diamond} \
        --db_dir /data/projects/p774_MARSD/databases/cazy --tf_cpu 32 \
        --stp_cpu 32 --dia_cpu 32
    ```

The file `overview.txt` within `dbcan_prediction_foldseek` will be used for the analysis.
