
    data <- readRDS("data/ahlmann_eltze/single_perturbation_results_predictions.RDS")
    cat("Total entries:", length(data), "\n")

    # Each entry: id, name, perturbation, prediction
    # name format: "dataset-split-model" e.g., "norman-1-scgpt"

    all_results <- list()

    for(i in seq_along(data)) {
      el <- data[[i]]

      # Parse name into components
      name_parts <- strsplit(el$name, "-")[[1]]
      dataset <- name_parts[1]
      split <- name_parts[2]
      model <- paste(name_parts[-(1:2)], collapse="-")

      # For each perturbation in this model run
      for(j in seq_along(el$perturbation)) {
        pert <- el$perturbation[j]
        pred <- el$prediction[[j]]

        if(length(pred) == 0) next

        # Compute RMSE vs zero (no-change baseline)
        nc_rmse <- sqrt(mean(pred^2))
        # L1 norm
        l1 <- mean(abs(pred))
        # Fraction of genes with |delta| > 0.01
        frac_nonzero <- mean(abs(pred) > 0.01)
        # Variance of prediction
        var_pred <- var(pred)

        all_results[[length(all_results) + 1]] <- data.frame(
          dataset = dataset,
          split = split,
          model = model,
          perturbation = pert,
          n_genes = length(pred),
          rmse_no_change = nc_rmse,
          l1_norm = l1,
          frac_nonzero = frac_nonzero,
          var_prediction = var_pred,
          stringsAsFactors = FALSE
        )
      }
      if(i %% 50 == 0) cat("Processed", i, "/", length(data), "entries\n")
    }

    result_df <- do.call(rbind, all_results)
    write.csv(result_df, "evidence/foundation_analysis/all_predictions.csv", row.names = FALSE)

    cat("\nTotal rows:", nrow(result_df), "\n")
    cat("Datasets:", unique(result_df$dataset), "\n")
    cat("Models:", sort(unique(result_df$model)), "\n")

    # Summary per dataset-model
    cat("\n=== Per dataset-model summary ===\n")
    agg <- aggregate(rmse_no_change ~ dataset + model, result_df,
                     function(x) c(mean=mean(x), sd=sd(x), n=length(x)))
    print(agg)
    