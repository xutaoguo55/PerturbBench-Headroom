"""Leave-perturbation-out evaluation on Norman 2019.

For each of 6 targets: train on 5, predict on 1.
Shows whether headroom-aware gating reduces prediction risk on held-out
perturbations with strong distributional response signals.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import anndata as ad
import scanpy as sc
from sklearn.linear_model import Ridge

TARGETS = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
N_HVG = 1000

def main() -> None:
    print("Loading Norman 2019...")
    adata = ad.read_h5ad("data/cache/norman2019/Norman2019_carf.h5ad")

    # Use cells with target perturbation or control
    labels = adata.obs["perturbation"].astype(str)
    ctrl_cells = labels == "control"
    print(f"  control cells: {ctrl_cells.sum()}")

    # Preprocess once
    print("Selecting HVGs...")
    sc.pp.highly_variable_genes(adata, n_top_genes=N_HVG)
    for t in TARGETS:
        if t in adata.var_names:
            adata.var.loc[t, "highly_variable"] = True
    adata = adata[:, adata.var["highly_variable"]].copy()
    genes = list(adata.var_names)
    print(f"  HVG shape: {adata.shape}")

    # Compute per-perturbation deltas: mean(log1p expression) for perturbed - control
    X_full = adata.X.toarray() if hasattr(adata.X, "toarray") else np.asarray(adata.X, dtype=float)
    ctrl_mean = X_full[ctrl_cells.to_numpy()].mean(axis=0)

    target_deltas: dict[str, np.ndarray] = {}
    target_cells: dict[str, int] = {}
    for t in TARGETS:
        mask = labels == t
        if mask.sum() > 30:
            target_deltas[t] = X_full[mask.to_numpy()].mean(axis=0) - ctrl_mean
            target_cells[t] = int(mask.sum())
    print(f"  targets with data: {list(target_deltas.keys())}")

    # Load headroom scores
    headroom = pd.read_csv("evidence/norman2019_headroom_2000perms.tsv", sep="\t")
    headroom_map = dict(zip(headroom["perturbation"], headroom["headroom_score"]))

    results: list[dict[str, object]] = []
    for held_out in target_deltas:
        train_targets = [t for t in target_deltas if t != held_out]
        # Build training matrix: each row = one target's delta
        X_train = np.vstack([target_deltas[t] for t in train_targets])
        # Simple feature: top-50 PCs of the delta vectors
        # For simplicity, use the gene-level delta directly with Ridge
        y_train = np.zeros(len(train_targets))  # placeholder; we predict gene-level

        # For each held-out target, predict delta using Ridge on training targets
        # Input features: per-gene deltas of training targets (rows = perturbations, cols = genes)
        # Predict: held-out delta (vector of length n_genes)

        model = Ridge(alpha=1.0)
        model.fit(X_train, np.ones(len(train_targets)))  # dummy y: we predict gene vectors

        # Actually, let's use a simpler approach: weighted average of training deltas
        # This is the perturbation-mean baseline from PerturbShift-UQ
        pred_mean = X_train.mean(axis=0)  # simple: mean of all training deltas

        # no-change prediction
        pred_no_change = np.zeros(len(genes))

        # True delta
        true_delta = target_deltas[held_out]

        rmse_no_change = float(np.sqrt(np.mean(true_delta ** 2)))
        rmse_pred = float(np.sqrt(np.mean((true_delta - pred_mean) ** 2)))

        h = headroom_map.get(held_out, float("nan"))
        results.append({
            "held_out": held_out,
            "headroom_score": h,
            "n_cells": target_cells[held_out],
            "rmse_no_change": rmse_no_change,
            "rmse_mean_predictor": rmse_pred,
            "overreach": rmse_pred - rmse_no_change,
        })
        print(f"  {held_out}: headroom={h:.2f}, "
              f"no_change_RMSE={rmse_no_change:.4f}, pred_RMSE={rmse_pred:.4f}, "
              f"overreach={rmse_pred - rmse_no_change:.4f}")

    df = pd.DataFrame(results)
    df = df.sort_values("headroom_score", ascending=False)
    print(f"\n=== Leave-Target-Out Results ===")
    print(df.to_string(index=False))

    # Stratify: high headroom (>5) vs low headroom (<5)
    high = df[df["headroom_score"] > 5]
    low = df[df["headroom_score"] < 5]
    print(f"\nHigh-headroom targets (>5, n={len(high)}):")
    print(f"  mean overreach: {high['overreach'].mean():.4f}")
    print(f"Low-headroom targets (<5, n={len(low)}):")
    print(f"  mean overreach: {low['overreach'].mean():.4f}")

    # Headroom-aware gate: predict only low-headroom targets, abstain on high-headroom
    # Gate: use mean predictor for low-headroom, no-change for high-headroom
    gate_rmse = []
    for _, row in df.iterrows():
        if row["headroom_score"] > 5:
            gate_rmse.append(row["rmse_no_change"])  # abstain -> use no-change
        else:
            gate_rmse.append(row["rmse_mean_predictor"])  # predict
    gate_mean_rmse = float(np.mean(gate_rmse))
    blind_mean_rmse = df["rmse_mean_predictor"].mean()
    no_change_mean_rmse = df["rmse_no_change"].mean()

    print(f"\n=== Decision Utility ===")
    print(f"  Always no-change:    RMSE = {no_change_mean_rmse:.4f}")
    print(f"  Always predict:      RMSE = {blind_mean_rmse:.4f}")
    print(f"  Headroom-gated (τ=5): RMSE = {gate_mean_rmse:.4f}")
    print(f"  Gate improvement over blind: {blind_mean_rmse - gate_mean_rmse:.4f}")
    print(f"  Gate improvement over no-change: {no_change_mean_rmse - gate_mean_rmse:.4f}")

    df.to_csv("evidence/norman2019_leave_target_out.csv", index=False)
    print("\nWrote evidence/norman2019_leave_target_out.csv")


if __name__ == "__main__":
    main()
