
    data <- readRDS("data/ahlmann_eltze/perturbation_results_predictions.RDS")
    cat("Entries:", length(data), "\n")

    # Find single-gene perturbations from scGPT (no + or _ in name)
    for(i in seq_along(data)) {
      el <- data[[i]]
      cat("\n=== Entry", i, ":", el$name, "===\n")

      # For scGPT/GEARS: filter to single-gene (no +, no _)
      single_idx <- which(!grepl("[_+]", el$perturbation))
      # For ground_truth/additive: map "TARGET+ctrl" -> "TARGET"
      if(length(single_idx) < 5) {
        # Try mapping: extract TARGET from "TARGET+ctrl"
        pert_names <- el$perturbation
        mapped <- gsub("\\+ctrl$", "", pert_names)
        # Keep only single-gene (no remaining +)
        single_idx <- which(!grepl("[+]", mapped))
        # Use mapped names for these
        if(length(single_idx) >= 5) {
          mat <- do.call(rbind, el$prediction[single_idx])
          rownames(mat) <- mapped[single_idx]
          fname <- paste0("evidence/collapse_analysis/matrix_", gsub("-", "_", el$name), ".csv")
          write.csv(mat, fname)
          cat("  wrote", fname, "(mapped TARGET+ctrl -> TARGET)\n")
          next
        }
      }

      cat("  single-gene perturbations:", length(single_idx), "\n")
      if(length(single_idx) < 5) next

      mat <- do.call(rbind, el$prediction[single_idx])
      rownames(mat) <- el$perturbation[single_idx]

      fname <- paste0("evidence/collapse_analysis/matrix_", gsub("-", "_", el$name), ".csv")
      write.csv(mat, fname)
      cat("  wrote", fname, "\n")
    }
    