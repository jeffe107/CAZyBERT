# 2. Fine-tuning CAZyBERT

## Fine-tuning ProteinBERT and storing the weights

We can proceed to fine-tune ProteinBERT by adjusting the code provided by the developers [here](https://github.com/nadavbra/protein_bert/blob/master/ProteinBERT%20demo.ipynb).

Before running the fine-tuning script, it is required to change the column names in the files containing the training, validation and test data:

??? terminal "Terminal"
    ```bash title="Terminal"
    sed -i '1s/Sequence,CAZy_category/seq,label/' project/split_data_finetuning/training/lignocellulases.train.csv
    sed -i '1s/Sequence,CAZy_category/seq,label/' project/split_data_finetuning/training/lignocellulases.valid.csv
    sed -i '1s/Sequence,CAZy_category/seq,label/' project/split_data_finetuning/training/lignocellulases.test.csv
    ```

Now, run the script:

??? terminal "Terminal"
    ```bash title="Terminal"
    python3 project/finetuning_proteinbert/finetune_proteinbert.py
    ```

!!! warning "ProteinBERT environment"
    This script should be run within the environment created for ProteinBERT, follow the installation instructions [here](https://github.com/nadavbra/protein_bert/blob/master/README.md#installation).

!!! note "Saved model weights"
    This script saves the model weights as `lignocellulases_weights.pkl` to be used afterwards for prediction with unlabeled sequences of up to 510 aa.

## Auxiliary scripts

Within the folder `auxiliary_scripts` there are some useful scripts (`plot_class_distr.py`, `plot_seq_length_dist.py`, `count_families.py`) to check the sequence length distribution or the number of sequences per CAZy family. These aspects are important given that using CAZyBERT is constrained by sequence length, and there are some CAZy families underrepresented, introducing an imbalance within the data for fine-tuning.
