# Results

!!! warning "Required data"
    Before running the code, please make sure that you have all the required data within the `data/` folder. You need to set the working directory as well in the directory `data/`.

## Fine-tuning results and performance test

??? abstract "R code"
    ```r title="fig1.R" linenums="1"
    library(ggforestplot)
    library(ggplot2)
    library(dplyr)
    library(pROC)
    library(PRROC)
    library(patchwork)
    library(reshape2)
    library(tidyverse)
    library(reticulate)  # for reading .npz files
    library(umap)
    library(scales)
    library(gghalves)
    library(cowplot)
    library(colorspace)
    library(ggdist)
    library(ggpp)

    # Plot 1 and 2
    prob_df <- read.csv("data/prob_testset_all.csv", check.names = FALSE)
    labels_df <- read.csv("data/labels_testset_all.csv")

    prob_df$true_label <- labels_df$label

    y_true      <- prob_df$true_label
    class_names <- setdiff(colnames(prob_df), "true_label")
    y_probs     <- as.matrix(prob_df[, class_names])

    # Binarize labels (one-vs-rest)
    y_true_bin <- sapply(class_names, function(cls) as.integer(y_true == cls))
    # y_true_bin is n_samples x n_classes

    # ── 2. Precision-Recall curves ────────────────────────────────────────────────

    # Per-class AP and curves
    ap_dict        <- numeric(length(class_names))
    names(ap_dict) <- class_names

    pr_curves_list <- vector("list", length(class_names))
    names(pr_curves_list) <- class_names

    for (cls in class_names) {
      scores <- y_probs[, cls]
      labels <- y_true_bin[, cls]

      pr_obj <- pr.curve(
        scores.class0 = scores[labels == 1],
        scores.class1 = scores[labels == 0],
        curve = TRUE
      )

      ap_dict[cls] <- pr_obj$auc.integral

      pr_curves_list[[cls]] <- data.frame(
        recall    = pr_obj$curve[, 1],
        precision = pr_obj$curve[, 2],
        class     = cls
      )
    }

    # Micro-average: flatten all classes
    micro_scores <- as.vector(y_probs)
    micro_labels <- as.vector(y_true_bin)

    pr_micro_obj  <- pr.curve(
      scores.class0 = micro_scores[micro_labels == 1],
      scores.class1 = micro_scores[micro_labels == 0],
      curve = TRUE
    )
    ap_micro  <- pr_micro_obj$auc.integral
    pr_micro_df <- data.frame(
      recall    = pr_micro_obj$curve[, 1],
      precision = pr_micro_obj$curve[, 2]
    )

    # Macro and weighted AP
    ap_macro    <- mean(ap_dict)
    class_counts <- colSums(y_true_bin)
    ap_weighted <- sum(ap_dict * class_counts) / sum(class_counts)

    # Top-5 and bottom-5 classes by AP
    sorted_ap     <- sort(ap_dict, decreasing = TRUE)
    top_classes   <- names(sorted_ap)[1:5]
    bottom_classes <- names(sorted_ap)[(length(sorted_ap) - 4):length(sorted_ap)]
    highlight_classes <- c(top_classes, bottom_classes)

    highlight_df <- bind_rows(pr_curves_list[highlight_classes])

    # ── 3. Plot: Precision-Recall ─────────────────────────────────────────────────

    # Build labels for highlighted classes
    highlight_labels <- setNames(
      sprintf("%s (AP=%.2f)", highlight_classes, ap_dict[highlight_classes]),
      highlight_classes
    )

    prevalence <- sum(y_true_bin) / length(y_true_bin)

    plot1 <- ggplot() +
      # Perfect classifier
      geom_step(
        data = data.frame(recall = c(0, 1, 1), precision = c(1, 1, prevalence)),
        aes(x = recall, y = precision),
        colour = "grey50", linewidth = 0.8, linetype = "dashed"
      ) +
      # Micro-average curve
      geom_line(
        data = pr_micro_df,
        aes(x = recall, y = precision),
        colour = "#0DC09D", linewidth = 1.5
      ) +
      annotate("text", x = 0.02, y = 0.23,
               label = sprintf("Micro-average (AP=%.2f)", ap_micro),
               hjust = 0, size = 4, colour = "#0DC09D", fontface = "bold"
      ) +
      annotate("text", x = 0.02, y = 0.15,
               label = sprintf("Macro-average AP=%.2f", ap_macro),
               hjust = 0, size = 4
      ) +
      annotate("text", x = 0.02, y = 0.07,
               label = sprintf("Weighted-average AP=%.2f", ap_weighted),
               hjust = 0, size = 4
      ) +
      scale_x_continuous(limits = c(0, 1), expand = c(0.01, 0)) +
      scale_y_continuous(limits = c(0, 1), expand = c(0.01, 0)) +
      labs(x = "Recall", y = "Precision") +
      theme_bw(base_size = 13) +
      theme(
        text       = element_text(family = "Helvetica"),
        panel.grid.minor = element_blank(),
        panel.grid.major = element_blank(),
        panel.border = element_rect(color = "black", fill = NA, linewidth = 1)
      ) +
      geom_segment(
        aes(x = 0, y = 1, xend = 1, yend = 0),
        colour = "darkgray", linewidth = 1, linetype = "dashed"
      )

    # ── 4. ROC curves ─────────────────────────────────────────────────────────────

    # Micro-average ROC
    roc_micro_obj <- roc(
      response  = as.vector(y_true_bin),
      predictor = as.vector(y_probs),
      quiet     = TRUE
    )
    roc_auc_micro <- as.numeric(auc(roc_micro_obj))

    roc_micro_df <- data.frame(
      fpr = 1 - roc_micro_obj$specificities,
      tpr = roc_micro_obj$sensitivities
    )

    # Per-class AUC (for macro / weighted)
    auc_per_class        <- numeric(length(class_names))
    names(auc_per_class) <- class_names

    for (cls in class_names) {
      labels <- y_true_bin[, cls]
      if (sum(labels) > 0) {
        roc_obj <- roc(response = labels, predictor = y_probs[, cls], quiet = TRUE)
        auc_per_class[cls] <- as.numeric(auc(roc_obj))
      }
    }

    roc_auc_macro    <- mean(auc_per_class[auc_per_class > 0])
    roc_auc_weighted <- sum(auc_per_class * class_counts) / sum(class_counts)

    # ── 5. Plot: ROC ──────────────────────────────────────────────────────────────

    plot2 <- ggplot() +
      # Random baseline
      geom_abline(
        slope = 1, intercept = 0,
        linetype = "dashed", colour = "darkgray", linewidth = 1
      ) +
      # Micro-average ROC
      geom_line(
        data = roc_micro_df,
        aes(x = fpr, y = tpr),
        colour = "#0DC09D", linewidth = 1.5
      ) +
      annotate(
        "text", x = 0.5, y = 0.15,
        label = sprintf("Micro-average (AUC=%.2f)", roc_auc_micro),
        hjust = 0, size = 4, colour = "#0DC09D", fontface = "bold"
      ) +
      scale_x_continuous(limits = c(0, 1), expand = c(0.01, 0)) +
      scale_y_continuous(limits = c(0, 1), expand = c(0.01, 0)) +
      labs(
        x = "False Positive Rate (FPR)",
        y = "True Positive Rate (TPR)"
      ) +
      theme_bw(base_size = 13) +
      theme(
        text       = element_text(family = "Helvetica"),
        axis.title.y = element_text(size = 12),
        panel.grid.minor = element_blank(),
        panel.grid.major = element_blank(),
        panel.border = element_rect(color = "black", fill = NA, linewidth = 1)
      )

    # Plot 3

    cm_df <- read.csv("data/confusion_matrix_test_all.csv")

    # Convert confusion matrix to numeric matrix
    cm <- as.matrix(cm_df[ , -1])  # if first col is "class", remove it; adjust if needed
    rownames(cm) <- cm_df$X   # set row names as class names

    # Precision, Recall, F1
    precision <- diag(cm) / colSums(cm)   # TP / (TP + FP)
    recall    <- diag(cm) / rowSums(cm)   # TP / (TP + FN)

    # F1 score per class
    f1 <- 2 * (precision * recall) / (precision + recall)
    f1[is.na(f1)] <- 0   # replace NaN with 0

    # Build F1 dataframe
    class_names <- rownames(cm)
    f1_df <- data.frame(class = class_names, f1 = f1, stringsAsFactors = FALSE)

    # Class counts (true samples per class)
    class_counts_df <- data.frame(
      class = rownames(cm),
      count = rowSums(cm),
      stringsAsFactors = FALSE
    )

    # Merge F1 with class counts
    freq_f1 <- f1_df %>%
      left_join(class_counts_df, by = "class") %>%
      mutate(count = ifelse(is.na(count), 0, count))

    families_highlight <- c("GH44", "GH94", "GH48")

    df_fam_high <- freq_f1[freq_f1$class %in% families_highlight,]
    fams_annotate <- df_fam_high$class

    plot3 <- ggplot(freq_f1, aes(x = count, y = f1)) +
      geom_point(alpha = 0.8, fill = "#0DC09D", size = 5, shape = 21) +
      scale_x_log10() +
      geom_hline(yintercept=0.5, linetype="dashed", color = "black")+
      labs(x = "Class frequency (log scale)", y = "F1 score" 
           ) +
      theme_bw()+
      theme(
        panel.background = element_blank(), 
        plot.background = element_blank(),
        panel.grid.major = element_blank(), 
        panel.grid.minor = element_blank(),
        text = element_text(size = 18),
        title = element_text(size=16),
        panel.border = element_rect(color = "black", fill = NA, linewidth = 1))+
      geom_point(data=df_fam_high, aes(x=count, y=f1), fill=NA, color="red", stroke=1, pch = 21, size = 7)+
      geom_label(data=df_fam_high, aes(label=class), nudge_x=0.2, nudge_y=0.1, size = 3)

    # Plot 4

    df <- read.csv("data/log_proteinbert_test_all.csv", header = FALSE)

    df$V1 <- factor(df$V1, levels=unique(df$V1))

    plot4 <- ggplot(df, aes(x = V1, y = V3, group=1)) +
      geom_line(color = "darkgray", linetype ="dashed", size = 1)+
      geom_point(aes(size = V2), alpha = 0.8, fill = "#0DC09D", shape = 21) +

      scale_size_continuous(breaks = c(10, 100, 1000, 10000),  # manually choose legend marks
                            labels = c("10", "100", "1k", "10k"),
                            range = c(2, 9), # control actual point size on the plot
                            name = "Number \nof sequences")+
      labs(x = "Sequence length", y = "Model accuracy") +
      theme_bw()+
      theme(
        text = element_text(size = 14, color = "black"),
        axis.text.x = element_text(angle = 45, hjust = 1),
        title = element_text(size=13),
        legend.key.size = unit(0.05, "cm"),
        legend.title = element_text(size = 10, face = "bold"),
        legend.text = element_text(size = 10),
        panel.background = element_blank(), 
        plot.background = element_blank(),
        panel.grid.major = element_blank(), 
        panel.grid.minor = element_blank(),
        panel.border = element_rect(color = "black", fill = NA, linewidth = 1)
      )+
      scale_y_continuous(expand = expansion(mult= c(0.1,0.2)))

    # Plot 5

    protbert_df <- read.csv("data/most_likely_class_test_all.csv")

    n_cazys <- as.data.frame(table(protbert_df$predicted_class))

    mean_protbert_df <- protbert_df %>%
      group_by(predicted_class) %>%
      summarise_at(vars(confidence), list(confidence = mean))

    mean_protbert_df <- mean_protbert_df[order(mean_protbert_df$confidence,decreasing=TRUE),]

    top_protbert_df <- mean_protbert_df[1:5,]
    classes_top <- top_protbert_df$predicted_class

    bottom_protbert_df <- mean_protbert_df[25:29,]
    classes_bottom <- bottom_protbert_df$predicted_class

    classes <- c(classes_top, classes_bottom)

    subset_protbert_df <- protbert_df[protbert_df$predicted_class %in% classes,]

    subset_protbert_df$label <- ifelse(subset_protbert_df$predicted_class %in% classes_top,
                             "Top", "Bottom")

    subset_protbert_df$label <- factor(subset_protbert_df$label, levels = c("Top", "Bottom"))

    supp.labs <- c("Top families", "Bottom families")
    names(supp.labs) <- c("Top", "Bottom")

    subset_protbert_df$predicted_class[subset_protbert_df$predicted_class == 'non-cazy'] <- 'Non-CAZy'

    COLOR_PALETTE <- c(
      '#e6194B', '#3cb44b', '#ffe119', '#4363d8', '#f58231',
      '#911eb4', '#42d4f4', '#f032e6', '#bfef45', '#fabed4'
    )

    plot5 <- ggplot(data = subset_protbert_df, aes(x=predicted_class, y=confidence)) +
      stat_boxplot(geom ='errorbar', color = "black")+
      geom_boxplot(outlier.colour = "black", outlier.shape = 1)+
      geom_jitter(aes(color = predicted_class),width = 0.2)+
      scale_color_manual(values = COLOR_PALETTE)+
      facet_grid(. ~ label, scales = "free", labeller = labeller(label = supp.labs))+
      theme_bw()+
      theme(legend.position="none",
            plot.background = element_blank(),
            panel.border = element_rect(colour = "black", fill = NA, linewidth = 1),
            panel.grid.minor = element_blank(),
            panel.grid.major = element_blank(),
            axis.text.x = element_text(size = 10, angle = 20, hjust = 1),
            axis.title.y = element_text(size = 12),
            axis.title.x = element_text(size = 14),
            strip.text = element_text(size = 10),
            axis.text.y = element_text(size = 12),
            )+
      labs(x= "CAZy family",
           y = "Prediction confidence")

    # Plot 6

    # Input file
    NPZ_FILE <- "data/proteinbert_global_embeddings_test_1000.npz"

    # Family filtering
    # Set to NULL to plot ALL families, or provide a character vector
    #FAMILIES_TO_PLOT <- NULL
    FAMILIES_TO_PLOT <- c("GH11","GH28", "GH29", "GH30","non-cazy","AA1","GH2","GH38","GH42","GH78")

    # UMAP hyperparameters
    UMAP_N_NEIGHBORS <- 15
    UMAP_MIN_DIST    <- 0.1
    UMAP_METRIC      <- "cosine"  # "euclidean", "cosine", "manhattan"

    # Visual styling
    POINT_SIZE  <- 5     # ggplot point size
    POINT_ALPHA <- 0.4
    FIGURE_WIDTH  <- 8      # inches
    FIGURE_HEIGHT <- 7      # inches
    DPI <- 300

    # Color palette (31 visually distinct colors)
    COLOR_PALETTE <- c(
      '#3cb44b','#4363d8','#f58231','#911eb4','#fabed4',
      '#e6194B','#ffe119','#42d4f4','#f032e6','#bfef45'
    )

    use_condaenv("base", required = TRUE)
    # Load .npz file using reticulate (numpy)
    np <- import("numpy")
    data <- np$load(NPZ_FILE, allow_pickle = TRUE)

    X <- data$f[["X"]]  # embeddings matrix
    y <- data$f[["y"]]  # labels

    if (!is.null(FAMILIES_TO_PLOT)) {
      mask <- y %in% FAMILIES_TO_PLOT
      X <- X[mask, ]
      y <- y[mask]
    }


    # Configure UMAP
    umap_config <- umap.defaults
    umap_config$n_neighbors <- UMAP_N_NEIGHBORS
    umap_config$min_dist    <- UMAP_MIN_DIST
    umap_config$metric      <- UMAP_METRIC
    umap_config$random_state <- 42

    # Run UMAP
    umap_result <- umap(X, config = umap_config)
    embedding_umap <- umap_result$layout

    # Create data frame
    y <- replace(y, y == "non-cazy", "Non-CAZy")

    families <- c("GH11","GH28", "GH29", "GH30","Non-CAZy","AA1","GH2","GH38","GH42","GH78")

    plot_data <- data.frame(
      UMAP1 = embedding_umap[, 1],
      UMAP2 = embedding_umap[, 2],
      Family = factor(y, levels = families)
    )

    # Assign colors to families
    family_colors <- setNames(COLOR_PALETTE[1:length(families)], families)

    plot6 <- ggplot(plot_data, aes(x = UMAP1, y = UMAP2, color = Family, fill = Family)) +
      geom_point(
        size = 3,
        alpha = 0.8,
        shape = 21,              # circle with both fill and border
        stroke = 0.3             # border thickness
      ) +
      scale_color_manual(values = rep("black", length(families))) +  # black borders
      scale_fill_manual(values = family_colors) +                     # colored fill
      labs(
        x = "UMAP 1",
        y = "UMAP 2"
      ) +
      theme(
        axis.title = element_text(size = 13),
        axis.text = element_text(size = 12),
        legend.title = element_text(size = 9, face = "bold"),
        legend.text = element_text(size = 8),
        legend.justification = c(1, 1),
        legend.key.size = unit(0.4, "cm"),
        panel.grid.major = element_blank(),
        panel.grid.minor = element_blank(),
        panel.background = element_blank(),
        plot.background = element_blank(),
        panel.border = element_rect(color = "black", fill = NA, linewidth = 1)
      ) +
      guides(
        fill = guide_legend(
          title = "CAZy Family",
          override.aes = list(size = 3, stroke = 0.5)
        ),
        color = "none"  # don't show color in legend (only fill)
      )

    # Plot 7

    normalize_family <- function(x) {
      x <- as.character(x)
      x <- str_replace(x, "_.*$", "")
      x
    }

    metrics_from_confmat <- function(cm) {
      cm <- as.matrix(cm)
      classes <- rownames(cm)
      N <- sum(cm)

      TP <- diag(cm)
      FN <- rowSums(cm) - TP
      FP <- colSums(cm) - TP

      precision <- ifelse(TP + FP == 0, 0, TP / (TP + FP))
      recall    <- ifelse(TP + FN == 0, 0, TP / (TP + FN))
      f1        <- ifelse(precision + recall == 0, 0,
                          2 * precision * recall / (precision + recall))

      support <- rowSums(cm)

      accuracy <- sum(TP) / N
      balanced_accuracy <- mean(recall[support > 0])
      f1_macro <- mean(f1[support > 0])
      f1_weighted <- sum(f1 * support) / sum(support)

      tibble(
        accuracy = accuracy,
        balanced_accuracy = balanced_accuracy,
        f1_macro = f1_macro,
        f1_weighted = f1_weighted
      )
    }

    process_confmat_file <- function(path) {
      cm <- read.csv(path, row.names = 1, check.names = FALSE)

      rownames(cm) <- normalize_family(rownames(cm))
      colnames(cm) <- normalize_family(colnames(cm))

      metrics_from_confmat(cm)
    }

    process_metrics_file <- function(path) {
      read.csv(path)
    }


    true_labels <- read.csv("data/true_labels_test_1000.csv", check.names = FALSE)

    true_labels$seq <- NULL

    cazylingua  = read.csv("data/cazylingua_test_1000.csv", stringsAsFactors = FALSE)

    ft_pBERT <- process_confmat_file("data/confusion_matrix_test_1000.csv") %>%
      mutate(model = "ft-ProteinBERT")

    ML_embeddings <- process_metrics_file("data/summary_metrics.csv")

    truth_df <- true_labels %>%
      mutate(
        seq_id = str_extract(true_labels$label, "^[^|]+"),
        true_class = str_extract(true_labels$label, "(?<=\\|).*"),
        true_class = normalize_family(true_class),
        true_class = ifelse(is.na(true_class), "non-cazy", true_class)
      ) %>%
      select(seq_id, true_class)

    pred_df <- cazylingua %>%
      mutate(
        seq_id = str_extract(cazylingua$Gene.ID, "^[^|]+"),
        pred_class = normalize_family(cazylingua$CAZyme.Family)
      ) %>%
      select(seq_id, pred_class)

    merged <- truth_df %>%
      left_join(pred_df, by = "seq_id") %>%
      mutate(
        pred_class = ifelse(is.na(pred_class), "non-cazy", pred_class)
      )

    all_classes <- sort(unique(c(merged$true_class, merged$pred_class)))

    cm <- table(
      factor(merged$true_class, levels = all_classes),
      factor(merged$pred_class, levels = all_classes)
    )

    cazylingua_res <- metrics_from_confmat(cm) %>%
      mutate(model = "cazylingua")

    results <- bind_rows(
      ft_pBERT,

      ML_embeddings,

      cazylingua_res,
    )


    long_res <- melt(results, id.vars = "model", 
                    value.name = "value", 
                    variable.name = "metric")

    long_res$label <- ifelse(long_res$model == 'cazylingua' | long_res$model == 'ft-ProteinBERT',
                             "Alone", "Embeddings + ML")

    long_res$model[long_res$model == "ft-ProteinBERT"] <- "CAZyBERT"

    plot7 <- ggplot(data = long_res, aes(x=model, y=value,fill=metric)) +
      geom_point(size = 6, shape = 21, alpha = 0.7)+
      geom_line(aes(group=model))+
      coord_flip()+
      theme_classic()+
      theme(
        plot.background = element_blank(),
        panel.grid.minor = element_blank(),
        panel.grid.major = element_blank(),
        legend.title = element_text(size = 16, face = "bold"),  # Increase legend title size
        legend.text = element_text(size = 12),
        axis.text.x = element_text(size = 16),
        axis.title = element_text(size = 16),
        axis.text.y = element_text(size=14, color = c("black",
                                                      "black",
                                                      "darkgray",
                                                      "darkgray",
                                                      "darkgray",
                                                      "darkgray"),
                                   face = "bold"),
        axis.ticks.x = element_blank(),
        strip.text = element_text(size = 12),
        axis.line = element_line(color = "black")
      )+
      labs(fill = "Metric",
           y = "Value",
           x = "")+
      scale_fill_discrete(labels = c('Accuracy',
                                   'Balanced accuracy',
                                   'Macro F1 score',
                                   'Weighted F1 score'),
                          type = c("#ff3cc7","#00e5e8","#ffc300", "#651e70"))+
      scale_x_discrete(breaks = c('cazylingua',
                                           'CAZyBERT',
                                           'LinearSVM',
                                           'LogisticRegression',
                                           'MLP',
                                           'RandomForest'),
                         labels = c('CAZyLingua',
                                  'CAZyBERT',
                                  'Linear SVM',
                                  'Logistic Regression',
                                  'MLP',
                                  'Random Forest'))+
      annotate("rect",
               xmin = 2.5,
               xmax = 6.5,
               ymin = 0.47,
               ymax = 1,
               alpha = 0.2,
               fill = "gray")+
      scale_y_continuous(expand = expansion(mult= c(0.01,0.01)))+
      annotate('text', x = 4.5, y = 0.95, 
               label = 'Embeddings + ML',
               size = 3.5,
               fontface='bold',
               angle='270',
               color = 'darkgray')

    layout <- "
    AB
    CD
    EF
    GG
    "
    fig1 <- free(plot1) + free(plot2) + free(plot3) + free(plot4) + free(plot5) + free(plot6) + free(plot7) + plot_layout(design = layout) +
      plot_annotation(tag_levels = list(c('a','b','c',
                                          'd', 'e', 'f',
                                          'g'))) & theme(plot.tag = element_text(size = 20, face = "bold"))
    ```

<figure markdown align="center">
  ![CAZyBERT performance on the test set](assets/images/plot_test_results.png)
</figure>

> **Fig. 1**. CAZyBERT performance on the test set measured according to different metrics. **a** Precision–recall (PR) curve for CAZy family classification, highlighting model performance under class imbalance conditions through micro, macro and weighted average values. **b** Receiver operating characteristic (ROC) curve showing the relationship between false positive rate (FPR) and true positive rate (TPR) across classification thresholds. **c** Relationship between class frequency (log-scaled) and per-class F1 score; families for which the classification was deficient are highlighted. **d** Model accuracy as a function of protein sequence length with the point size indicating the number of sequences in each length batch. **e** Distribution of prediction confidence scores for a selection of CAZy families according to their average confidence prediction (left: families with the highest values, right: families with the lowest values). **f** UMAP visualization of global protein embeddings for the same CAZy families previously mentioned, extracted from the base ProteinBERT model using the 900-sequence test set. **g** Comparative performance metrics across models, featuring CAZyBERT, CAZyLingua, and classical machine-learning classifiers (Random Forest, Multilayer Perceptron, Logistic Regression and Linear Support Vector Machine) trained on the base ProteinBERT embeddings of the 900-sequence test set. Metrics shown include accuracy, balanced accuracy, macro-averaged and weighted F1 scores.

!!! bug "Conda environment"
    This code chunk requires to count with Conda installed and a base environment detectable.

## _Structural homologs_ annotation

??? abstract "R code"
    ```r title="fig2.R" linenums="1"
    df_pred_protbert <- read.csv("data/most_likely_class_foldseek_1000.csv")

    df_pred_protbert <- df_pred_protbert[df_pred_protbert$confidence > 0.9,]

    df_dbcan <- read.csv("data/overview_dbcan_foldseek_1000.txt",
                         sep = "\t")

    df_cazylingua <- read.csv("data/output_cazylingua_pred_foldseek_1000.csv")

    df_ecofold <- read.csv("data/selected_seqs_foldseek_1000.ecofolddb_annotations.txt",
                           sep = "\t")

    fasta_to_csv <- function(fasta_path, output_path) {

      lines <- readLines(fasta_path)

      headers <- lines[startsWith(lines, ">")]

      # Collapse multi-line sequences
      sequences <- character()
      current_seq <- c()

      for (line in lines) {
        if (startsWith(line, ">")) {
          if (length(current_seq) > 0) {
            sequences <- c(sequences, paste(current_seq, collapse = ""))
            current_seq <- c()
          }
        } else {
          current_seq <- c(current_seq, line)
        }
      }
      # Add last sequence
      sequences <- c(sequences, paste(current_seq, collapse = ""))

      df <- data.frame(
        header   = sub(".*\\|", "", headers),   # keep everything after "|"
        sequence = sequences
      )

      write.csv(df, output_path, row.names = FALSE)
      return(df)
    }

    df_homologs <- fasta_to_csv("data/selected_seqs_foldseek_1000.fa", "output.csv")

    homologs_fams <- as.data.frame(table(df_homologs$header))
    colnames(homologs_fams)[2] ="Foldseek"

    counts_protbert <- as.data.frame(table(df_pred_protbert$predicted_class))
    colnames(counts_protbert)[2] ="CAZyBERT"

    df_cazylingua$CAZyme.Family <- sub("_\\d+$", "", sub(".*\\|", "", df_cazylingua$CAZyme.Family))
    counts_cazylingua <- as.data.frame(table(df_cazylingua$CAZyme.Family))
    colnames(counts_cazylingua)[2] ="CAZyLingua"

    counts_ecofold <- as.data.frame(table(df_ecofold$Protein))
    colnames(counts_ecofold)[2] ="CAZyFoldDB"

    merged_df <- merge(homologs_fams, counts_protbert, by = "Var1", all = TRUE)
    merged_df <- merge(merged_df, counts_cazylingua, by = "Var1", all = TRUE)
    merged_df <- merge(merged_df, counts_ecofold, by = "Var1", all = TRUE)

    # Helper: parse a raw cell into a vector of clean family names
    parse_families <- function(x) {
      if (is.na(x) || x == "-") return(character(0))

      x %>%
        str_split("\\+") %>%          # split on "+" for multiple families
        unlist() %>%
        str_remove("\\(.*\\)") %>%    # remove (43-171) style suffixes — HMMER
        str_remove("_\\d+$") %>%      # collapse GH30_1 → GH30
        str_trim() %>%
        .[. != ""]
    }

    # Count families per tool
    count_families <- function(df, col) {
      df[[col]] %>%
        map(parse_families) %>%
        unlist() %>%
        table() %>%
        as.data.frame() %>%
        setNames(c("family", "count")) %>%
        arrange(desc(count))
    }

    hmmer_counts   <- count_families(df_dbcan, "HMMER")
    colnames(hmmer_counts)[1] ="Var1"
    colnames(hmmer_counts)[2] ="HMMER"

    diamond_counts <- count_families(df_dbcan, "DIAMOND")
    diamond_counts <- diamond_counts %>% filter(!str_starts(family, "3\\."))
    colnames(diamond_counts)[1] ="Var1"
    colnames(diamond_counts)[2] ="DIAMOND"

    merged_df <- merge(merged_df, hmmer_counts, by = "Var1", all = TRUE)
    merged_df <- merge(merged_df, diamond_counts, by = "Var1", all = TRUE)

    merged_df <- merged_df[order(merged_df$Foldseek, decreasing=TRUE),]

    mean_df_pred_protbert <- df_pred_protbert %>%
      group_by(predicted_class) %>%
      summarise_at(vars(confidence), list(confidence = mean))

    mean_df_cazylingua <- df_cazylingua %>%
      group_by(CAZyme.Family) %>%
      summarise_at(vars(Probability), list(confidence = mean))

    rownames(merged_df) <- NULL

    top_merged_df <- merged_df[1:28,]

    long_top_merged_df <- melt(top_merged_df, id.vars = "Var1", 
                     value.name = "count", 
                     variable.name = "approach")

    colnames(mean_df_cazylingua)[1] ="predicted_class"
    colnames(mean_df_cazylingua)[2] ="CAZyLingua"
    colnames(mean_df_pred_protbert)[2] ="CAZyBERT"

    confidence_df <- merge(mean_df_cazylingua, mean_df_pred_protbert, by = "predicted_class", all = TRUE)
    classes_2_keep <- top_merged_df$Var1
    confidence_df <- confidence_df[confidence_df$predicted_class %in% classes_2_keep,]
    confidence_df[is.na(confidence_df)] <- 0
    rownames(confidence_df) <- NULL

    long_confidence_df <- melt(confidence_df, id.vars = "predicted_class", 
                               value.name = "confidence", 
                               variable.name = "approach")

    colnames(long_top_merged_df)[1] <- "predicted_class"

    long_top_merged_df$predicted_class <- as.character(long_top_merged_df$predicted_class)

    df_foldseek <- long_top_merged_df %>%
      left_join(long_confidence_df, by = c("predicted_class", "approach")) %>%
      mutate(bar_type = if_else(!is.na(confidence), "confidence", "regular"))

    cellulases <- c('GH5', 'GH6', 'GH9', 'GH44', 'GH45', 'GH48', 'GH8', 'GH10',
                    'GH11', 'GH12', 'GH26', 'GH28', 'GH53', 'GH1', 'GH2', 'GH3',
                    'GH29', 'GH30','GH35', 'GH38', 'GH39', 'GH42', 'GH43', 'GH94', 'GH51',
                    'GH78', 'AA1', 'AA3')

    categories <- c('Cellulases', 'Cellulases', 'Cellulases', 'Cellulases', 'Cellulases', 'Cellulases',
                    'Endo-hemicellulases', 'Endo-hemicellulases', 'Endo-hemicellulases',
                    'Endo-hemicellulases', 'Endo-hemicellulases', 'Endo-hemicellulases',
                    'Endo-hemicellulases', 'Oligosaccharide-degrading enzymes',
                    'Oligosaccharide-degrading enzymes', 'Oligosaccharide-degrading enzymes',
                    'Oligosaccharide-degrading enzymes', 'Oligosaccharide-degrading enzymes',
                    'Oligosaccharide-degrading enzymes', 'Oligosaccharide-degrading enzymes',
                    'Oligosaccharide-degrading enzymes', 'Oligosaccharide-degrading enzymes',
                    'Oligosaccharide-degrading enzymes', 'Oligosaccharide-degrading enzymes',
                    'Debranching enzymes', 'Debranching enzymes',
                    'Laccases', 'Cellobiose-dehydrogenases')

    df_foldseek$predicted_class <- factor(df_foldseek$predicted_class, levels = unique(cellulases))

    classes_foldseek <- df_foldseek$predicted_class

    df_4_boxplot <- df_pred_protbert[df_pred_protbert$predicted_class %in% classes_foldseek,]

    outliers_df <- df_4_boxplot %>%
      group_by(predicted_class) %>%
      mutate(
        q1     = quantile(confidence, 0.25),
        q3     = quantile(confidence, 0.75),
        iqr    = q3 - q1,
        is_outlier = confidence < (q1 - 1.5 * iqr) | confidence > (q3 + 1.5 * iqr)
      ) %>%
      filter(is_outlier)

    outliers_df$predicted_class <- factor(outliers_df$predicted_class, levels = unique(cellulases))

    all_levels <- levels(outliers_df$predicted_class)  # includes the missing level
    stripes_ref <- data.frame(predicted_class = factor(all_levels, levels = all_levels))

    colors_categories <- c("#994C00","#ff3cc7","#651e70","#00e5e8","#22ae63","#ffc300")

    df_enzy <- as.data.frame(cellulases)
    colnames(df_enzy)[1] <- "predicted_class"
    df_enzy$category <- categories
    df_enzy$predicted_class <- factor(df_enzy$predicted_class, levels = unique(cellulases))

    colors_approaches <- c("#52428C","#0DC09D","#FA6863","#BABE23","#F18046","#3D95FD")

    count_plot <- ggplot(df_foldseek, aes(y = predicted_class, x = count, fill = approach)) +
      geom_stripes(odd = "lightgray", even = "white")+
      geom_point(size = 4, shape =21, alpha = 0.9) +
      theme_forest()+
      geom_vline(xintercept = c(50, 100, 150), linetype = "dashed",
                 colour = "black")+
      scale_x_continuous(expand = expansion(mult= c(0.05,0.03)), breaks = seq(0, 150, by = 25))+
      labs(x = "Counts", fill = "Approach")+
      theme(axis.line.x = element_line(color = "black"),
            panel.grid.major = element_blank(),
            panel.grid.minor = element_blank(),
            panel.background = element_blank(),
            axis.text.y = element_blank(),
            axis.title.y = element_blank(),
            legend.title = element_text(size = 14, face = "bold"),  # Increase legend title size
            legend.text = element_text(size = 12),
            legend.key.size = unit(0.5, "cm"))+
      scale_fill_manual(values=colors_approaches)

    df_foldseek[is.na(df_foldseek)] = 0

    df_sum_approach <- df_foldseek %>% 
      group_by(approach) %>% 
      summarise(total=sum(count))

    test_barplot <- ggplot(df_sum_approach, aes(x=reorder(approach, -total), y=total, fill=approach))+
      geom_bar(stat="identity", color = "black")+
      theme_classic()+
      theme(legend.position = "None",
            axis.text.x = element_blank(),
            axis.title.x = element_text(size = 12),
            axis.ticks.x = element_blank(),
            axis.title.y = element_blank(),
            axis.text.y = element_text(size = 10))+
      scale_y_continuous(position = "right", breaks = seq(200, 1000, by = 200),
                         expand = expansion(mult= c(0.02,0.05)))+
      scale_x_discrete(expand = expansion(mult= c(0.1,0.4)))+
      labs(x = "Total families classified")+
      scale_fill_manual(values=colors_approaches)

    conf_plot <- ggplot(data = df_4_boxplot, aes(y = predicted_class, x = confidence)) +   
      theme_forest() +
      geom_stripes(data = stripes_ref, aes(y = predicted_class), inherit.aes = FALSE,
                   odd = "lightgray", even = "white")+
      stat_summary(fun.data = "mean_cl_normal",show.legend = FALSE,size = .2,
                   position = position_dodge2nudge(width = .2))+
      theme(legend.position = "none",
            axis.text.y = element_blank(),
            axis.title.y = element_blank(),
            axis.ticks.y = element_blank(),
            axis.ticks.x = element_blank(),
            axis.line.x = element_line(color = "black"),
            panel.grid.major = element_blank(),
            panel.grid.minor = element_blank(),
            panel.background = element_blank(),
            axis.title.x = element_text(face = "bold")
            )+
      scale_y_discrete(drop = FALSE)+
      labs(x = "ProteinBERT prediction confidence")+
      geom_point(data = outliers_df, aes(y = predicted_class, x = confidence),
                 shape = 21, fill = "#0DC09D", colour = "black", size = 2, alpha = 0.9)+
      scale_x_continuous(expand = expansion(mult= c(0.1,0.05)))+
      geom_vline(xintercept = c(0.9), linetype = "dashed",
                 colour = "black")

    p_y <-
      ggplot(df_enzy) +
      geom_col(aes(y = predicted_class, x = 1, fill = category), alpha = 0.7, color = "black")+
      scale_fill_manual(values=colors_categories)+
      theme(axis.text.x = element_blank(), 
            axis.title.x = element_blank(), 
            axis.ticks.x = element_blank(), 
            axis.ticks.y = element_blank(),
            panel.background = element_blank(), 
            plot.background = element_blank(),
            axis.text.y = element_text(color = 'black', size = 12),
            axis.title.y = element_text(color = 'black', size = 14),
            strip.background = element_blank(),
            strip.text.y = element_blank(),
            strip.text.x = element_blank(),
            strip.text = element_blank(),
            strip.placement = "outside",
            legend.title = element_text(size = 14, face = "bold"),  # Increase legend title size
            legend.text = element_text(size = 12),
            legend.key.size = unit(0.5, "cm"),
            plot.margin = unit(c(0,0,0,0), "cm"))+
      labs( tag = "Enzyme type", y = "Predicted CAZy family", fill = "Enzyme type")+
      theme( plot.tag = element_text(angle = 45, size = 8, face = "bold"),
             plot.tag.position = c(0.55,0.02))

    fig2 <- p_y + count_plot + conf_plot + 
      inset_element(free(test_barplot), left = 1.4, bottom = 0.005, right = 1.15, top = 0.27) +
      plot_layout(guides = 'collect',widths = c(0.02,0.5,0.5))
    ```

<figure markdown align="center">
  ![Structural homologs annotation results](assets/images/plot_foldseek_results.png)
</figure>

> **Fig. 2**. Comparison of the number of protein sequences (structural homologs) classified as belonging to lignocellulose-degradation CAZy families by CAZyBERT, CAZyLingua, CAZyFoldDB-annotate (labeled as CAZyFoldDB), HMMER, and DIAMOND as implemented in dbCAN3. Query sequences were obtained by searching the ESMAtlas-30 using Foldseek, with protein structures retrieved from the AlphaFold DB as queries. The AlphaFold structures correspond to proteins with known CAZy annotations. Colored bars on the left indicate the type of enzyme: cellulases, cellobiose-dehydrogenases, debranching enzymes, endo-hemicellulases, laccases and oligosaccharide-degrading enzymes. On the right panel, it is shown the distribution of prediction confidence scores produced by CAZyBERT; colored points correspond to confidence outlier values. The inset bar plot (bottom right) summarizes the total number of distinct CAZy families detected by each method.

## MAG annotation

??? abstract "R code"
    ```r title="fig3.R" linenums="1"
    library(ggforce)
    library(glue)
    library(scales)

    counts <- read.csv("data/combined_family_counts_filtered.csv", stringsAsFactors = FALSE)

    remove_bins <- readLines("data/bins_to_remove.txt")
    remove_bins <- trimws(remove_bins)
    remove_bins <- remove_bins[remove_bins != ""]

    quality <- read.delim("data/quality_report.tsv", stringsAsFactors = FALSE, check.names = FALSE)
    quality <- quality %>%
      filter(!Name %in% remove_bins) %>%
      mutate(Completeness = as.numeric(Completeness))

    cellulases <- c(
      "GH5", "GH6", "GH9", "GH44", "GH45", "GH48", "GH8", "GH10",
      "GH11", "GH12", "GH26", "GH28", "GH53", "GH1", "GH2", "GH3",
      "GH29", "GH30", "GH35", "GH38", "GH39", "GH42", "GH43", "GH94",
      "GH51", "GH67", "GH78", "AA1", "AA2", "AA3"
    )

    categories <- c(
      "Cellulases", "Cellulases", "Cellulases", "Cellulases", "Cellulases", "Cellulases",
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
      "Laccases", "Laccases", "Cellobiose-dehydrogenases"
    )

    category_levels <- sort(unique(categories))

    df_enzy <- data.frame(
      predicted_class = factor(cellulases, levels = cellulases),
      category = factor(categories, levels = category_levels)
    )

    counts <- counts %>%
      filter(bin %in% quality$Name) %>%
      mutate(
        tool = ifelse(tool == "cazybert", "CAZyBERT", tool),
        predicted_class = factor(family, levels = cellulases)
      )

    point_df <- counts %>%
      group_by(predicted_class, tool) %>%
      summarise(mean_count = mean(count), .groups = "drop") %>%
      mutate(tool = factor(tool, levels = c("HMMER", "DIAMOND", "CAZyBERT")))

    colors_categories <- c(
      "Cellobiose-dehydrogenases" = "#994C00",
      "Cellulases" = "#ff3cc7",
      "Debranching enzymes" = "#651e70",
      "Endo-hemicellulases" = "#00e5e8",
      "Laccases" = "#22ae63",
      "Oligosaccharide-degrading enzymes" = "#ffc300"
    )

    colors_approaches <- c(
      "HMMER" = "#F18046",
      "DIAMOND" = "#3D95FD",
      "CAZyBERT" = "#0DC09D"
    )

    p_y <- ggplot(df_enzy) +
      geom_col(aes(y = predicted_class, x = 1, fill = category), alpha = 0.7, color = "black") +
      scale_fill_manual(values = colors_categories) +
      theme(
        axis.text.x = element_blank(),
        axis.title.x = element_blank(),
        axis.ticks.x = element_blank(),
        axis.ticks.y = element_blank(),
        panel.background = element_blank(),
        plot.background = element_blank(),
        axis.text.y = element_text(color = "black", size = 12),
        axis.title.y = element_text(color = "black", size = 14),
        strip.background = element_blank(),
        strip.text.y = element_blank(),
        strip.text.x = element_blank(),
        strip.text = element_blank(),
        strip.placement = "outside",
        legend.position = "bottom",
        legend.title = element_text(size = 14, face = "bold"),
        legend.text = element_text(size = 12),
        legend.key.size = unit(0.5, "cm"),
        plot.margin = unit(c(0, 0, 0, 0), "cm"),
        legend.direction = "vertical",
        legend.box = "vertical",
      ) +
      labs(tag = "Enzyme type", y = "Predicted CAZy family", fill = "Enzyme type") +
      theme(
        plot.tag = element_text(angle = 45, size = 8, face = "bold"),
        plot.tag.position = c(0.55, 0.02)
      )

    count_plot <- ggplot(point_df, aes(y = predicted_class, x = mean_count, fill = tool)) +
      geom_stripes(odd = "lightgray", even = "white") +
      geom_point(size = 4, shape = 21, alpha = 0.9) +
      theme_forest() +
      geom_vline(xintercept = c(10, 20, 30), linetype = "dashed", colour = "black") +
      scale_x_continuous(
        expand = expansion(mult = c(0.05, 0.03)),
        breaks = seq(0, 35, by = 5)
      ) +
      labs(x = "Mean CAZy count per MAG", fill = "Approach") +
      theme(
        axis.line.x = element_line(color = "black"),
        panel.grid.major = element_blank(),
        panel.grid.minor = element_blank(),
        panel.background = element_blank(),
        axis.text.y = element_blank(),
        axis.title.y = element_blank(),
        legend.position = "bottom",
        legend.title = element_text(size = 14, face = "bold"),
        legend.text = element_text(size = 12),
        legend.key.size = unit(0.5, "cm"),
        legend.direction = "vertical",
        legend.box = "vertical"
      ) +
      scale_fill_manual(values = colors_approaches)

    cazybert_quality <- counts %>%
      filter(tool == "CAZyBERT") %>%
      inner_join(quality %>% select(Name, Completeness, Contamination, Total_Coding_Sequences), by = c("bin" = "Name")) %>%
      mutate(
        count = count / Total_Coding_Sequences * 1000,
        quality_group = ifelse(Completeness >= 90 & Contamination <= 5, "High", "Mid")
      )

    gradient_df <- cazybert_quality %>%
      group_by(predicted_class, quality_group) %>%
      summarise(total = sum(count), .groups = "drop") %>%
      pivot_wider(names_from = quality_group, values_from = total, values_fill = 0) %>%
      mutate(
        predicted_class = factor(predicted_class, levels = cellulases),
        High = ifelse(is.na(High), 0, High),
        Mid = ifelse(is.na(Mid), 0, Mid)
      )

    all_levels <- levels(df_enzy$predicted_class)
    stripes_ref <- data.frame(predicted_class = factor(all_levels, levels = all_levels))

    gradient_points <- gradient_df %>%
      pivot_longer(cols = c(Mid, High), names_to = "quality_group", values_to = "total") %>%
      mutate(
        quality_group = factor(
          quality_group,
          levels = c("Mid", "High"),
          labels = c("MQ MAGs", "HQ MAGs")
        )
      )

    gradient_plot <- ggplot(gradient_df, aes(y = predicted_class)) +
      theme_forest() +
      geom_stripes(
        data = stripes_ref, aes(y = predicted_class), inherit.aes = FALSE,
        odd = "lightgray", even = "white"
      ) +
      geom_link(
        data = gradient_df,
        aes(
          x = Mid, xend = High,
          y = predicted_class, yend = predicted_class,
          colour = after_stat(index)
        ),
        inherit.aes = FALSE,
        linewidth = 3.5,
        n = 1000,
        show.legend = FALSE
      ) +
      geom_point(
        data = gradient_points,
        aes(x = total, y = predicted_class, fill = quality_group),
        inherit.aes = FALSE,
        shape = 23, size = 3, color = "#555555", stroke = 0.4
      ) +
      scale_colour_gradient(low = "lightgray", high = "#3CB999") +
      scale_fill_manual(
        values = c("MQ MAGs" = "white", "HQ MAGs" = "#3CB999"),
        name = "MAG quality"
      ) +
      geom_vline(xintercept = c(500, 1000), linetype = "dashed", colour = "black") +
      scale_x_continuous(expand = expansion(mult = c(0.05, 0.05))) +
      scale_y_discrete(drop = FALSE) +
      labs(x = "Mean CAZyBERT classifications per 1,000 CDS", y = NULL) +
      theme(
        legend.position = "inside",
        legend.position.inside = c(1, 1),
        #legend.background = element_rect(fill = "white", color = "black", linewidth = 0.4),
        legend.justification = c(1, 1),
        legend.key.size = unit(0.2, "cm"),
        legend.direction = "vertical",
        legend.box = "vertical",
        legend.title = element_text(face = "bold"),
        axis.text.y = element_blank(),
        axis.title.y = element_blank(),
        axis.ticks.y = element_blank(),
        axis.ticks.x = element_blank(),
        axis.line.x = element_line(color = "black"),
        panel.grid.major = element_blank(),
        panel.grid.minor = element_blank(),
        panel.background = element_blank()
      )

    colors_completeness <- c(
      ">=90%" = "#3c318e",
      ">80%" = "#517499",
      ">70%" = "#a0ffeb",
      ">60%" = "#baeaa2",
      ">50%" = "#eae4aa"
    )

    bar_df <- counts %>%
      inner_join(quality %>% select(Name, Completeness, Total_Coding_Sequences), by = c("bin" = "Name")) %>%
      mutate(
        count = count / Total_Coding_Sequences * 1000,
        completeness_level = cut(
          Completeness,
          breaks = c(50, 60, 70, 80, 90, 100),
          include.lowest = TRUE,
          right = FALSE,
          labels = c(">50%", ">60%", ">70%", ">80%", ">=90%")
        ),
        completeness_level = factor(
          completeness_level,
          levels = c(">=90%", ">80%", ">70%", ">60%", ">50%")
        ),
        tool = factor(tool, levels = c("HMMER", "DIAMOND", "CAZyBERT"))
      ) %>%
      group_by(tool, completeness_level) %>%
      summarise(total = sum(count), .groups = "drop")

    bar_plot <- ggplot(bar_df, aes(x = tool, y = total, fill = completeness_level)) +
      geom_bar(stat = "identity", color = "black") +
      theme_classic() +
      theme(
        legend.position = "inside",
        legend.direction = "vertical",
        legend.box = "vertical",
        legend.position.inside = c(0.2, 0.6),
        axis.text.x = element_text(size = 8, angle = 45, hjust = 1, face = "bold"),
        axis.title.x = element_text(size = 10),
        axis.ticks.x = element_blank(),
        axis.title.y = element_text(face = "bold", size = 10),
        axis.text.y = element_text(size = 8),
        legend.title = element_text(size = 9, face = "bold"),
        legend.text = element_text(size = 8),
        legend.background = element_rect(fill = "white", color = "black", linewidth = 0.4),
        legend.key.size = unit(0.25, "cm"),
        #legend.position = "none"
      ) +
      scale_y_continuous(
        position = "right",
        expand = expansion(mult = c(0.02, 0.03))
      ) +
      scale_x_discrete(expand = expansion(mult = c(0.1, 0.3))) +
      labs(x = "Approach", fill = "Completeness", y = "Annotated CAZymes \n per 1000 CDS") +
      scale_fill_manual(values = colors_completeness, drop = FALSE)

    design = "
    ABBCCD
    ABBCCD
    ABBCCE
    "

    barplot_kept <- wrap_elements(bar_plot)

    fig3 <- p_y + count_plot + gradient_plot + guide_area() +
      free(barplot_kept) +
      plot_layout(design = design, guides = 'collect',widths = c(0.02,0.35,0.05,0.5))
    ```
<figure markdown align="center">
  ![CAZyBERT performance on MAG set](assets/images/plot_mags_results.png)
</figure>

> **Fig. 3**. Comparison of CAZy families associated with lignocellulose degradation detected by HMMER and DIAMOND (as implemented in dbCAN3) and CAZyBERT across the filtered MAG set (n = 298). All CAZy counts were normalized per 1,000 coding sequences using the total coding sequences (CDS) of each MAG. Colored bars on the left indicate the enzyme type: cellulases, cellobiose-dehydrogenases, debranching enzymes, endo-hemicellulases, laccases, and oligosaccharide-degrading enzymes. The left panel shows the mean normalized CAZy count per MAG for each family and approach. The right panel shows normalized CAZyBERT counts per 1,000 CDS, with gradient-colored lines connecting mid-quality MAGs (white diamonds; MQ defined as completeness ≥50% and contamination ≤10%) and high-quality MAGs (teal diamonds; HQ, defined as completeness ≥90% and contamination ≤5%). The inset stacked bar plot at the bottom right summarizes the total normalized CAZy counts per 1,000 CDS for each approach, stratified by MAG completeness (≥90%, >80%, >70%, >60%, and >50%, as labeled).