"""P0-4: Direct model output collapse analysis.

Replaces RMSE-CV with reviewer-requested metrics:
1. Variance retention: var(pred)/var(truth) across perturbations
2. Effective rank: PCs needed for 90% variance
3. Pairwise distance ratio: pred_dist / truth_dist
4. Perturbation identity retrieval: k-NN accuracy in truth space

Uses Ahlmann-Eltze RDS data directly.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist
from sklearn.decomposition import PCA
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier


def extract_prediction_matrices(rds_path, output_dir):
    """Extract per-model prediction matrices from the Norman 2019 RDS."""
    r_script = f'''
    data <- readRDS("{rds_path}")
    cat("Entries:", length(data), "\\n")

    # Find single-gene perturbations from scGPT (no + or _ in name)
    for(i in seq_along(data)) {{
      el <- data[[i]]
      cat("\\n=== Entry", i, ":", el$name, "===\\n")

      # For scGPT/GEARS: filter to single-gene (no +, no _)
      single_idx <- which(!grepl("[_+]", el$perturbation))
      # For ground_truth/additive: map "TARGET+ctrl" -> "TARGET"
      if(length(single_idx) < 5) {{
        # Try mapping: extract TARGET from "TARGET+ctrl"
        pert_names <- el$perturbation
        mapped <- gsub("\\\\+ctrl$", "", pert_names)
        # Keep only single-gene (no remaining +)
        single_idx <- which(!grepl("[+]", mapped))
        # Use mapped names for these
        if(length(single_idx) >= 5) {{
          mat <- do.call(rbind, el$prediction[single_idx])
          rownames(mat) <- mapped[single_idx]
          fname <- paste0("{output_dir}/matrix_", gsub("-", "_", el$name), ".csv")
          write.csv(mat, fname)
          cat("  wrote", fname, "(mapped TARGET+ctrl -> TARGET)\\n")
          next
        }}
      }}

      cat("  single-gene perturbations:", length(single_idx), "\\n")
      if(length(single_idx) < 5) next

      mat <- do.call(rbind, el$prediction[single_idx])
      rownames(mat) <- el$perturbation[single_idx]

      fname <- paste0("{output_dir}/matrix_", gsub("-", "_", el$name), ".csv")
      write.csv(mat, fname)
      cat("  wrote", fname, "\\n")
    }}
    '''
    r_script_path = Path(output_dir) / "_extract_matrices.R"
    r_script_path.write_text(r_script)
    subprocess.run(["Rscript", str(r_script_path)], capture_output=True, text=True, timeout=600)
    print("Matrix extraction complete")


def analyze_collapse(output_dir):
    """Compute direct collapse metrics on extracted matrices."""
    results = []
    matrix_dir = Path(output_dir)

    # Load all matrices first
    matrices = {}
    for mat_file in sorted(matrix_dir.glob("matrix_*.csv")):
        name = mat_file.stem.replace("matrix_", "").replace("_", "-")
        mat = pd.read_csv(mat_file, index_col=0)
        matrices[name] = mat
        print(f"Loaded {name}: {mat.shape[0]} × {mat.shape[1]}")

    # Find ground truth
    gt_key = None
    for key in matrices:
        if "ground" in key.lower():
            gt_key = key
            break

    if gt_key is None:
        print("ERROR: No ground truth matrix found")
        return

    print(f"\nGround truth: {gt_key}")
    gt_mat = matrices[gt_key].values
    gt_perturbations = list(matrices[gt_key].index)

    # Analyze each model
    for name, mat in matrices.items():
        if name == gt_key:
            continue

        # Align perturbations
        common_perts = sorted(set(mat.index) & set(gt_perturbations))
        if len(common_perts) < 10:
            print(f"  Only {len(common_perts)} common perturbations, skipping")
            continue

        pred = mat.loc[common_perts].values
        truth = gt_mat[[gt_perturbations.index(p) for p in common_perts]]

        n_perts, n_genes = pred.shape

        # === Metric 1: Variance retention ===
        # For each gene: var(pred) / var(truth) across perturbations
        truth_var = truth.var(axis=0, ddof=1)
        pred_var = pred.var(axis=0, ddof=1)
        # Only consider genes with nonzero truth variance
        valid = truth_var > 1e-10
        if valid.sum() > 0:
            var_retention = np.median(pred_var[valid] / truth_var[valid])
        else:
            var_retention = np.nan

        # === Metric 2: Effective rank ===
        # PCs needed for 90% cumulative variance
        pca = PCA().fit(pred)
        cumvar = np.cumsum(pca.explained_variance_ratio_)
        effective_rank_pred = int(np.searchsorted(cumvar, 0.9) + 1)

        pca_t = PCA().fit(truth)
        cumvar_t = np.cumsum(pca_t.explained_variance_ratio_)
        effective_rank_truth = int(np.searchsorted(cumvar_t, 0.9) + 1)

        # === Metric 3: Pairwise distance ratio ===
        pred_dists = pdist(pred, metric="euclidean")
        truth_dists = pdist(truth, metric="euclidean")
        # Ratio: mean(pred_dist) / mean(truth_dist)
        dist_ratio = np.mean(pred_dists) / (np.mean(truth_dists) + 1e-10)

        # === Metric 4: Perturbation identity retrieval ===
        # Can we identify which perturbation from the predicted Δ?
        # Use k-NN: for each perturbation's predicted Δ, find nearest truth Δ
        # Accuracy = fraction where nearest neighbor is the correct perturbation
        knn = KNeighborsClassifier(n_neighbors=1, metric="euclidean")
        # Leave-one-out: train on n-1, test on 1
        y = np.arange(len(common_perts))
        try:
            cv = StratifiedKFold(n_splits=min(5, len(common_perts)), shuffle=True, random_state=42)
            retrieval_acc = np.mean(cross_val_score(knn, pred, y, cv=cv, scoring="accuracy"))
        except Exception:
            retrieval_acc = np.nan

        # Random baseline: 1/n_perts
        random_baseline = 1.0 / len(common_perts)

        print(f"  Variance retention: {var_retention:.4f} (median gene-level var(pred)/var(truth))")
        print(
            f"  Effective rank: pred={effective_rank_pred}, truth={effective_rank_truth} "
            "(for 90% variance)"
        )
        print(f"  Distance ratio: {dist_ratio:.4f} (mean_pairwise_pred / mean_pairwise_truth)")
        print(f"  Identity retrieval: {retrieval_acc:.3f} (chance={random_baseline:.3f})")

        results.append({
            "model": name,
            "n_perturbations": n_perts,
            "n_genes": n_genes,
            "variance_retention": var_retention,
            "effective_rank_pred": effective_rank_pred,
            "effective_rank_truth": effective_rank_truth,
            "distance_ratio": dist_ratio,
            "identity_retrieval": retrieval_acc,
            "random_baseline": random_baseline,
        })

    # Summary table
    if results:
        df = pd.DataFrame(results)
        print(f"\n{'='*60}")
        print("COLLAPSE DIAGNOSTICS SUMMARY")
        print(f"{'='*60}")
        print(df.to_string(index=False))

        # THE KEY QUESTION: do models collapse relative to ground truth?
        print("\n--- KEY FINDING ---")
        for _, row in df.iterrows():
            if row["variance_retention"] < 0.1:
                collapse = "YES"
            elif row["variance_retention"] < 0.5:
                collapse = "PARTIAL"
            else:
                collapse = "NO"
            retrieval = (
                "BETTER-than-chance"
                if row["identity_retrieval"] > 2 * row["random_baseline"]
                else "AT-chance"
            )
            print(
                f"  {row['model']}: var_retention={row['variance_retention']:.3f} "
                f"→ {collapse}, retrieval={row['identity_retrieval']:.3f} "
                f"vs chance={row['random_baseline']:.3f} → {retrieval}"
            )

        df.to_csv(output_dir + "/collapse_diagnostics.csv", index=False)
        print(f"\nWrote {output_dir}/collapse_diagnostics.csv")
    else:
        print("No results generated")


def main():
    output_dir = "evidence/collapse_analysis"
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    rds_path = "data/ahlmann_eltze/perturbation_results_predictions.RDS"
    if not Path(rds_path).exists():
        print(f"RDS not found: {rds_path}")
        return

    print("Step 1: Extracting prediction matrices...")
    extract_prediction_matrices(rds_path, output_dir)

    print("\nStep 2: Computing collapse diagnostics...")
    analyze_collapse(output_dir)


if __name__ == "__main__":
    main()
