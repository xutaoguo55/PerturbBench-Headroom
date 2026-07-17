"""Leave-target-out with PGAA-prior on Norman 2019.

For each held-out target:
1. Run PGAA-W on training targets -> per-gene z-scores
2. Build a gene-level "responsiveness prior" from mean z-score across training targets
3. Predict held-out delta as: alpha * prior * mean_train_delta
   where alpha calibrates the scale on training data
4. Compare RMSE against:
   - no_change (zeros)
   - mean_predictor (simple average of training deltas)
   - pgaa_prior (PGAA-weighted prediction)
   - pgaa_prior_gated (use prior only when headroom < threshold)

This replaces the abstention-only gate with a distribution-aware predictor.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import anndata as ad
import scanpy as sc
from sklearn.linear_model import Ridge
from scipy.optimize import minimize_scalar

from pgaa.core.prt import prt_s1_test

TARGETS = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
N_HVG = 1000
SEED = 42


def compute_pgaa_prior(X, genes, target, perturbed_idx, control_idx):
    """Run PGAA-W on one target, return per-gene z-scores."""
    # prt_s1_test expects target to be in genes list
    n_pert = len(perturbed_idx)
    n_ctrl = len(control_idx)
    test_idx = np.concatenate([perturbed_idx, control_idx])
    X_sub = X[test_idx]
    N_sub = len(test_idx)

    from pgaa.core.prt import wasserstein_1d

    D = np.zeros(N_sub, dtype=bool)
    D[:n_pert] = True

    tidx = genes.index(target)
    other_idx = [i for i in range(len(genes)) if i != tidx]
    Y_other = X_sub[:, other_idx]

    # Observed Wasserstein
    obs_w = np.array([wasserstein_1d(Y_other[D, g], Y_other[~D, g])
                      for g in range(len(other_idx))])

    # Null with 500 perms (faster for prior construction)
    n_perms = 500
    rng = np.random.default_rng(SEED)
    null_w = np.zeros((n_perms, len(other_idx)))
    for b in range(n_perms):
        D_perm = rng.permutation(D)
        null_w[b] = np.array([wasserstein_1d(Y_other[D_perm, g], Y_other[~D_perm, g])
                              for g in range(len(other_idx))])

    p_perm = (null_w >= obs_w[None, :]).sum(axis=0) + 1
    p_perm = p_perm / (n_perms + 1)
    scale = np.sqrt(min(n_pert, n_ctrl))
    obs_std = obs_w * scale
    null_std = null_w * scale
    null_mean = null_std.mean(axis=0)
    null_sd = null_std.std(axis=0)
    z_score = (obs_std - null_mean) / (null_sd + 1e-15)

    # Map back to full gene index (excluding target)
    z_full = np.zeros(len(genes))
    for gi, z in zip(other_idx, z_score):
        z_full[gi] = z
    return z_full, dict(zip([genes[i] for i in other_idx], z_score))


def main() -> None:
    print("Loading Norman 2019...")
    adata_all = ad.read_h5ad("data/cache/norman2019/Norman2019_carf.h5ad")
    np.random.seed(SEED)

    # Preprocess
    sc.pp.highly_variable_genes(adata_all, n_top_genes=N_HVG)
    for t in TARGETS:
        if t in adata_all.var_names:
            adata_all.var.loc[t, "highly_variable"] = True
    adata_all = adata_all[:, adata_all.var["highly_variable"]].copy()
    genes = list(adata_all.var_names)
    X_full = adata_all.X.toarray() if hasattr(adata_all.X, "toarray") else np.asarray(adata_all.X, dtype=float)

    labels = adata_all.obs["perturbation"].astype(str)
    ctrl_mask = (labels == "control").to_numpy()

    # Load headroom
    headroom = pd.read_csv("evidence/norman2019_headroom_2000perms.tsv", sep="\t")
    headroom_map = dict(zip(headroom["perturbation"], headroom["headroom_score"]))

    # 1. Compute target deltas and PGAA profiles for ALL targets
    print("\n=== Computing PGAA profiles for all targets ===")
    target_deltas = {}
    target_cells_count = {}
    pgaa_profiles = {}  # target -> per-gene z-score array

    for t in TARGETS:
        pert_mask = (labels == t).to_numpy()
        n_pert = pert_mask.sum()
        if n_pert < 30:
            continue
        # Subsample
        pert_idx_all = np.flatnonzero(pert_mask)
        n_p = min(500, len(pert_idx_all))
        pert_idx = np.random.choice(pert_idx_all, size=n_p, replace=False)
        ctrl_available = np.flatnonzero(ctrl_mask)
        n_c = min(500, len(ctrl_available))
        ctrl_idx = np.random.choice(ctrl_available, size=n_c, replace=False)

        all_idx = np.concatenate([pert_idx, ctrl_idx])
        X = X_full[all_idx]
        perturbed_idx = np.arange(0, n_p)
        control_idx = np.arange(n_p, n_p + n_c)

        # Delta
        pert_mean = X[:n_p].mean(axis=0)
        ctrl_mean_all = X_full[ctrl_mask].mean(axis=0)
        target_deltas[t] = pert_mean - ctrl_mean_all
        target_cells_count[t] = int(n_pert)

        # PGAA profile
        print(f"  {t} ({n_pert} cells): computing PGAA-W...")
        z_full, z_dict = compute_pgaa_prior(X, genes, t, perturbed_idx, control_idx)
        # winsorize
        z_full = np.clip(z_full, -20, 20)
        pgaa_profiles[t] = z_full
        n_sig = int((np.abs(z_full) > 3).sum())
        print(f"    n_sig(z>3)={n_sig}, top_gene={max(z_dict, key=lambda k: abs(z_dict[k]))}(z={z_dict[max(z_dict, key=lambda k: abs(z_dict[k]))]:.1f})")

    # 2. Leave-target-out with PGAA-prior prediction
    print(f"\n=== Leave-Target-Out with PGAA prior ===")
    results = []
    for held_out in target_deltas:
        train_targets = [t for t in target_deltas if t != held_out]

        # Simple mean predictor: average of training deltas (PerturbShift-UQ perturbation_mean)
        mean_pred = np.mean([target_deltas[t] for t in train_targets], axis=0)

        # PGAA-prior predictor:
        # For each gene, compute "consensus responsiveness" = mean z-score across training targets
        # Genes with high consensus z -> more likely to respond -> scale up
        # Genes with low consensus z -> less likely to respond -> scale down
        prior_z = np.mean([pgaa_profiles[t] for t in train_targets], axis=0)

        # Rescale: sigmoid-like squashing, then multiply by mean_pred
        # prior_weight = tanh(clip(z/3, -2, 2)) maps z to [0,1]-like range
        # Actually simpler: prior_weight = 0.5 + 0.5 * tanh(z/3)  -> [0, 1]
        prior_weight = 0.5 + 0.5 * np.tanh(prior_z / 3.0)

        # Optimize alpha to minimize error on training targets
        def train_rmse(alpha):
            errs = []
            for t in train_targets:
                # predict t using other training targets
                other = [u for u in train_targets if u != t]
                other_mean = np.mean([target_deltas[u] for u in other], axis=0)
                other_z = np.mean([pgaa_profiles[u] for u in other], axis=0)
                other_w = 0.5 + 0.5 * np.tanh(other_z / 3.0)
                pred = alpha * other_w * other_mean
                errs.append(np.mean((target_deltas[t] - pred) ** 2))
            return np.mean(errs)

        res = minimize_scalar(train_rmse, bounds=(0.01, 3.0), method="bounded")
        alpha = res.x

        # Predict held-out
        pgaa_pred = alpha * prior_weight * mean_pred

        true_delta = target_deltas[held_out]
        rmse_no_change = float(np.sqrt(np.mean(true_delta ** 2)))
        rmse_mean = float(np.sqrt(np.mean((true_delta - mean_pred) ** 2)))
        rmse_pgaa = float(np.sqrt(np.mean((true_delta - pgaa_pred) ** 2)))

        h = headroom_map.get(held_out, float("nan"))
        results.append({
            "held_out": held_out,
            "headroom_score": h,
            "n_cells": target_cells_count[held_out],
            "rmse_no_change": rmse_no_change,
            "rmse_mean_pred": rmse_mean,
            "rmse_pgaa_prior": rmse_pgaa,
            "alpha": alpha,
            "overreach_mean": rmse_mean - rmse_no_change,
            "overreach_pgaa": rmse_pgaa - rmse_no_change,
        })
        print(f"  {held_out}: h={h:.2f}, alpha={alpha:.3f}, "
              f"no_change={rmse_no_change:.4f}, mean={rmse_mean:.4f}, "
              f"pgaa_prior={rmse_pgaa:.4f}")

    df = pd.DataFrame(results).sort_values("headroom_score", ascending=False)
    print(f"\n=== Results ===")
    print(df.to_string(index=False))

    # Decision utility
    # Gate: use PGAA-prior when headroom < 5, else no-change (high-headroom = predictor fails)
    gate_rmse_pgaa = 0.0
    gate_rmse_mean = 0.0
    for _, row in df.iterrows():
        if row["headroom_score"] > 5:
            gate_rmse_pgaa += row["rmse_no_change"]
            gate_rmse_mean += row["rmse_no_change"]
        else:
            gate_rmse_pgaa += row["rmse_pgaa_prior"]
            gate_rmse_mean += row["rmse_mean_pred"]
    n = len(df)
    gate_rmse_pgaa /= n
    gate_rmse_mean /= n

    print(f"\n=== Decision Utility (tau=5, high-abstain) ===")
    print(f"  Always no-change:       {df['rmse_no_change'].mean():.4f}")
    print(f"  Always mean predict:    {df['rmse_mean_pred'].mean():.4f}")
    print(f"  Always PGAA-prior:      {df['rmse_pgaa_prior'].mean():.4f}")
    print(f"  Gated mean predict:     {gate_rmse_mean:.4f}")
    print(f"  Gated PGAA-prior:       {gate_rmse_pgaa:.4f}")
    print(f"  PGAA-prior vs mean:     {df['rmse_mean_pred'].mean() - df['rmse_pgaa_prior'].mean():.4f}")
    print(f"  Gated PGAA vs no-change:{df['rmse_no_change'].mean() - gate_rmse_pgaa:.4f}")

    df.to_csv("evidence/norman2019_pgaa_prior_results.csv", index=False)
    print("\nWrote evidence/norman2019_pgaa_prior_results.csv")


if __name__ == "__main__":
    main()
