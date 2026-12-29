# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "keras==3.15.1",
#     "numpy==2.5.2",
#     "pandas==3.0.5",
#     "protein-bert==1.0.0",
#     "requests==2.34.2",
#     "tensorflow==2.21.0",
#     "tf-keras==2.21.0",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    mo.center(mo.image(src="https://raw.githubusercontent.com/jeffe107/CAZyBERT/main/CAZyBERT_logo.png", height=200))


@app.cell
def _():
    # Welcome to [CAZyBERT](https://gitlab.com/jeffe107/cazybert)!
    return


@app.cell
def _(mo):
    mo.md(r"""
    CAZyBERT is a fine-tuned version of [ProteinBERT](https://github.com/agemagician/ProtTrans), which was obtained after using a subset of the CAZy database to direct the model to recognize 30 families involved in lignocellulose degradation. As the main advantage, CAZyBERT can identify sequences that are missed by HMMER or DIAMOND (the main components of dbCAN3).

    To use this application:

    1. Upload a FASTA file with the sequences that you want to classify.
    2. The application will automatically perform the classification.
    3. Please be patient, it may take some time.
    4. You will be provided with a plot showing the number of sequences belonging to each CAZy family, as well as with a CSV file with the family prediction per sequence, along with the confidence values.

    Constraints:

    1. This version is limited to sequences up to 510 amino acids (it filters out automatically).
    2. Given that this application is hosted under the free tier of marimo, please do not upload more than 1000 sequences per run.
    """)


@app.cell
def _(mo):
    # Create a file upload button restricted to fasta types
    fasta_upload = mo.ui.file(filetypes=[".fasta", ".fa"], label="Upload FASTA")
    fasta_upload
    return (fasta_upload,)


@app.cell
def read_fasta_sequences():
    def read_fasta_sequences(fasta_file):
        sequences = []
        seq = []
        with open(fasta_file, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line.startswith(">"):
                    if seq:
                        sequences.append("".join(seq))
                        seq = []
                else:
                    seq.append(line)
            if seq:
                sequences.append("".join(seq))
        return sequences

    def fasta_to_header_list(fasta):
        headers = []
        with open(fasta) as f:
            for line in f:
                if line.startswith(">"):
                    headers.append(line.strip()[1:])
        return headers

    return fasta_to_header_list, read_fasta_sequences


@app.cell
def _(fasta_to_header_list, fasta_upload, mo, read_fasta_sequences):
    mo.stop(not fasta_upload.value, mo.md("⬆️ Upload a FASTA file to begin.").callout(kind="info"))

    import tempfile

    if fasta_upload.value:
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".fasta", delete=False) as tmp:
            tmp.write(fasta_upload.contents())
            tmp_path = tmp.name

        seqs = read_fasta_sequences(tmp_path)
        headers = fasta_to_header_list(tmp_path)

    mo.md(f"Loaded **{len(seqs)}** sequences.")
    return headers, seqs


@app.cell
def _():
    return


@app.cell
def _():
    import requests
    from pathlib import Path

    model_path = Path("https://media.githubusercontent.com/media/Brandes-Lab/proteinbert_data_files/master/epoch_92400_sample_23500000.pkl")  # adjust to your persistent storage path
    model_path.parent.mkdir(parents=True, exist_ok=True)

    if not model_path.exists():
        url = "https://media.githubusercontent.com/media/Brandes-Lab/proteinbert_data_files/master/epoch_92400_sample_23500000.pkl"
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(model_path, "wb") as weights:
                for chunk in r.iter_content(chunk_size=8 * 1024 * 1024):
                    weights.write(chunk)
    return Path, model_path, requests


@app.cell
def _(Path, requests):
    ligno_path = Path("https://media.githubusercontent.com/media/jeffe107/CAZyBERT/main/lignocellulases_weights_copy.pkl")  # adjust to your persistent storage path
    ligno_path.parent.mkdir(parents=True, exist_ok=True)

    if not ligno_path.exists():
        urrl = "https://media.githubusercontent.com/media/jeffe107/CAZyBERT/main/lignocellulases_weights_copy.pkl"
        with requests.get(urrl, stream=True) as rr:
            rr.raise_for_status()
            with open(ligno_path, "wb") as weights_ligno:
                for chunky in rr.iter_content(chunk_size=8 * 1024 * 1024):
                    weights_ligno.write(chunky)
    return (ligno_path,)


@app.cell
def _():
    import os
    os.environ["TF_USE_LEGACY_KERAS"] = "1"
    env_ready = True


@app.cell
def _(model_path):
    import tf_keras
    from proteinbert import load_pretrained_model_from_dump
    from proteinbert.conv_and_global_attention_model import create_model

    pretrained_model_generator, input_encoder = load_pretrained_model_from_dump(model_path, create_model_function=create_model, create_model_kwargs= {}, optimizer_class=tf_keras.optimizers.Adam, lr=2e-04, other_optimizer_kwargs={}, annots_loss_weight=1, load_optimizer_weights=False)
    return input_encoder, pretrained_model_generator


@app.cell
def _(ligno_path, pretrained_model_generator):
    import pickle
    import pandas as pd
    from sklearn.model_selection import train_test_split
    from proteinbert import OutputType, OutputSpec, FinetuningModelGenerator, finetune, evaluate_by_len, log
    from proteinbert.conv_and_global_attention_model import get_model_with_hidden_layers_as_outputs
    import numpy as np

    OUTPUT_TYPE = OutputType(False, 'categorical')

    UNIQUE_LABELS = ['AA1', 'AA2', 'AA3', 'GH1', 'GH10', 'GH11', 'GH12', 'GH2', 'GH26', 'GH28', 'GH29', 'GH3', 'GH30', 'GH35', 'GH38', 'GH39', 'GH42', 'GH43', 'GH44', 'GH45', 'GH48', 'GH5', 'GH51', 'GH53', 'GH6', 'GH67', 'GH78', 'GH8', 'GH9', 'GH94', 'non-cazy']

    OUTPUT_SPEC = OutputSpec(OUTPUT_TYPE, UNIQUE_LABELS)
  
    seq_len = 512

    # unpickling the weights
    with open(ligno_path, 'rb') as f:
        saved_model_weights = pickle.load(f)

    model_generator = FinetuningModelGenerator(pretrained_model_generator, OUTPUT_SPEC, 
                                               pretraining_model_manipulation_function = get_model_with_hidden_layers_as_outputs, 
                                               dropout_rate = 0.5,
                                                model_weights = saved_model_weights,
                                                    )
    model = model_generator.create_model(seq_len)
    return UNIQUE_LABELS, model, np, pd


@app.cell
def _(headers, mo, seqs):
    indeces = []

    for i in range(len(seqs)):
        if len(seqs[i]) > 510:
            indeces.append(i)

    for index in sorted(indeces, reverse=True):
        del seqs[index]
        del headers[index]

    mo.md(f"Classifying **{len(seqs)}** sequences of length <510 amino acids.")


@app.cell
def _(input_encoder, model, pd, seqs):
    X = input_encoder.encode_X(seqs, 512)

    y = model.predict(X, batch_size=32)

    df_y = pd.DataFrame(y, columns=[f"class_{i}" for i in range(y.shape[1])])
    return (df_y,)


@app.cell
def _(UNIQUE_LABELS, df_y, pd):
    df_y.columns = UNIQUE_LABELS

    # Get the predicted class (argmax over columns)
    predicted_class = df_y.idxmax(axis=1)   # class name with max probability
    predicted_prob = df_y.max(axis=1)       # corresponding probability

    # Store results
    results = pd.DataFrame({
        "sequence_id": [f"seq_{i}" for i in range(len(df_y))],
        "predicted_class": predicted_class,
        "confidence": predicted_prob
    })
    return (results,)


@app.cell
def _(np, pd, results):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 9,
        "axes.linewidth": 0.8,
        "axes.edgecolor": "#333333",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "text.color": "#111111",
        "axes.labelcolor": "#111111",
        "pdf.fonttype": 42,   # editable text in Illustrator/Inkscape
        "ps.fonttype": 42,
    })

    POINT_COLOR = "#2b6ca3"
    BOX_FACE = "#a9c9e2"
    BOX_EDGE = "#2b6ca3"
    GRID_COLOR = "#dddddd"
    UNCLASSIFIED_LABEL = "Unclassified"
    UNCLASSIFIED_COLOR = "#999999"

    CELLULASE_CATEGORY_MAP = pd.DataFrame({
        "predicted_class": [
            "GH5", "GH6", "GH9", "GH44", "GH45", "GH48",
            "GH8", "GH10", "GH11", "GH12", "GH26", "GH28", "GH53",
            "GH1", "GH2", "GH3", "GH29", "GH30", "GH35", "GH38",
            "GH39", "GH42", "GH43", "GH94",
            "GH51", "GH67", "GH78",
            "AA1", "AA2", "AA3",
        ],
        "category": [
            "Cellulase", "Cellulase", "Cellulase", "Cellulase", "Cellulase", "Cellulase",
            "Endo-hemicellulases", "Endo-hemicellulases", "Endo-hemicellulases",
            "Endo-hemicellulases", "Endo-hemicellulases", "Endo-hemicellulases",
            "Endo-hemicellulases",
            "Oligosaccharide-degrading enzymes", "Oligosaccharide-degrading enzymes",
            "Oligosaccharide-degrading enzymes", "Oligosaccharide-degrading enzymes",
            "Oligosaccharide-degrading enzymes", "Oligosaccharide-degrading enzymes",
            "Oligosaccharide-degrading enzymes", "Oligosaccharide-degrading enzymes",
            "Oligosaccharide-degrading enzymes", "Oligosaccharide-degrading enzymes",
            "Oligosaccharide-degrading enzymes",
            "Debranching enzymes", "Debranching enzymes", "Debranching enzymes",
            "Laccase", "Lignin-peroxidase", "Cellobiose-dehydrogenase",
        ],
    })
 
    # Fixed category display order + color palette (colorblind-friendly, Okabe-Ito based)
    CATEGORY_ORDER = [
        "Cellulase",
        "Endo-hemicellulases",
        "Oligosaccharide-degrading enzymes",
        "Debranching enzymes",
        "Laccase",
        "Lignin-peroxidase",
        "Cellobiose-dehydrogenase",
        UNCLASSIFIED_LABEL,
    ]
    CATEGORY_COLORS = {
        "Cellulase": "#0072B2",
        "Endo-hemicellulases": "#D55E00",
        "Oligosaccharide-degrading enzymes": "#009E73",
        "Debranching enzymes": "#CC79A7",
        "Laccase": "#E69F00",
        "Lignin-peroxidase": "#56B4E9",
        "Cellobiose-dehydrogenase": "#8D6A00",
        UNCLASSIFIED_LABEL: UNCLASSIFIED_COLOR,
    }
 
    df_plot = results.dropna(subset=["predicted_class", "confidence"])
 
    # Attach functional category (classes absent from the mapping, e.g. "non-cazy",
    # are kept and labeled as Unclassified rather than silently dropped)
    df_plot = df_plot.merge(CELLULASE_CATEGORY_MAP, on="predicted_class", how="left")
    df_plot["category"] = df_plot["category"].fillna(UNCLASSIFIED_LABEL)
 
    # Per-class summary table, ordered by category (fixed order) then by
    # descending count within each category
    counts = df_plot["predicted_class"].value_counts()
    class_info = (
        df_plot.drop_duplicates("predicted_class")[["predicted_class", "category"]]
        .set_index("predicted_class")
    )
    class_info["count"] = counts
    class_info["category"] = pd.Categorical(
        class_info["category"], categories=CATEGORY_ORDER, ordered=True
    )
    class_info = class_info.sort_values(["category", "count"], ascending=[True, True])
 
    order = class_info.index.tolist()          # ascending -> largest class ends up near the top
    n_classes = len(order)
    counts_ordered = class_info["count"]
    conf_by_class = [df_plot.loc[df_plot["predicted_class"] == c, "confidence"].values for c in order]
    colors_ordered = [CATEGORY_COLORS[class_info.loc[c, "category"]] for c in order]
 
    y_pos = np.arange(n_classes)

    # Alternating white/gray background bands, one per row (predicted class),
    # purely to guide the eye across each line of the plot
    STRIPE_COLOR = "#e6e6e6"

    # ----------------------------------------------------------------------
    # 4. Figure
    # ----------------------------------------------------------------------
    fig_height = max(4.5, n_classes * 0.24)
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(9.5, fig_height), sharey=True,
        gridspec_kw={"width_ratios": [1, 1.2]}
    )

    # --- Background row stripes (drawn first, behind everything) -----------
    for yyy in y_pos:
        if yyy % 2 == 1:   # alternate: white, gray, white, gray...
            ax1.axhspan(yyy - 0.5, yyy + 0.5, color=STRIPE_COLOR, zorder=0)
            ax2.axhspan(yyy - 0.5, yyy + 0.5, color=STRIPE_COLOR, zorder=0)

    # --- Panel A: counts (lollipop / point plot), colored by category -------
    ax1.hlines(y_pos, xmin=0, xmax=counts_ordered.values,
               color="#cccccc", linewidth=1.1, zorder=1)
    ax1.scatter(counts_ordered.values, y_pos,
                color=colors_ordered, s=40, zorder=2, edgecolor="white", linewidth=0.5)
 
    for yy, c in zip(y_pos, counts_ordered.values):
        ax1.text(c + counts_ordered.values.max() * 0.02, yy, f"{c}",
                  va="center", ha="left", fontsize=8.5, color="#333333")
 
    ax1.set_xlabel("Number of sequences")
    ax1.set_title("A", loc="left", fontweight="bold", fontsize=11)
    ax1.set_xlim(0, counts_ordered.values.max() * 1.18)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="x", color=GRID_COLOR, linewidth=0.6, zorder=0)
    ax1.set_axisbelow(True)
 
    # --- Panel B: confidence distribution (boxplot), colored by category ----
    bp = ax2.boxplot(
        conf_by_class, positions=y_pos, vert=False, widths=0.6,
        patch_artist=True, showfliers=True,
        flierprops=dict(marker="o", markersize=2.5, markerfacecolor="#666666",
                         markeredgecolor="none", alpha=0.5),
        medianprops=dict(color="#222222", linewidth=1.4),
        whiskerprops=dict(color="#555555", linewidth=0.9),
        capprops=dict(color="#555555", linewidth=0.9),
        boxprops=dict(linewidth=0.9),
    )
    for patch, color in zip(bp["boxes"], colors_ordered):
        patch.set_facecolor(color)
        patch.set_edgecolor(color)
        patch.set_alpha(0.55)
 
    ax2.set_xlabel("Prediction confidence")
    ax2.set_title("B", loc="left", fontweight="bold", fontsize=11)
    ax2.set_xlim(0, 1.05)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="x", color=GRID_COLOR, linewidth=0.6, zorder=0)
    ax2.set_axisbelow(True)
 
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(order, fontsize=8)
    ax1.set_ylim(-0.8, n_classes - 0.2)

    ax2.tick_params(axis="y", labelleft=True, labelsize=8)
 
    # --- Shared legend for enzyme category ----------------------------------
    present_categories = [c for c in CATEGORY_ORDER if c in class_info["category"].unique()]
    legend_handles = [
        Patch(facecolor=CATEGORY_COLORS[c], edgecolor=CATEGORY_COLORS[c], label=c)
        for c in present_categories
    ]
    fig.legend(
        handles=legend_handles, title="Enzyme category",
        loc="lower center", ncol=3, frameon=False,
        bbox_to_anchor=(0.5, -0.1), fontsize=8, title_fontsize=8.5,
    )
 
    fig.suptitle("Summary of predicted classes and prediction confidence",
                 fontsize=11.5, fontweight="bold", y=1.02)
 
    #plt.tight_layout()
    plt.gca()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Please download your CSV file, **once the button appears**.
    """)


@app.cell
def _(mo, results):
    csv_download = mo.download(
        data=results.to_csv(index=False).encode("utf-8"),
        filename="results.csv",
        mimetype="text/csv",
        label="Download CSV",
    )
    mo.hstack([csv_download])


if __name__ == "__main__":
    app.run()
