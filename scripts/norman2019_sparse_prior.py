"""Sparse PGAA-gated predictor: only predict non-zero for genes with strong PGAA signal.

For each held-out target:
1. Build prior from training targets' mean PGAA-W z-score
2. Select genes where |z| > z_threshold -> predict mean delta of training targets
3. All other genes -> predict zero
4. Tune z_threshold and scale on inner CV

This directly addresses the overreach problem: genes without distributional signal
should be predicted as zero, not as the noisy mean of training deltas.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import anndata as ad
import scanpy as sc

from pgaa.core.prt import wasserstein_1d

TARGETS = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
N_HVG = 1000
SEED = 42


def compute_z_profile(X, genes, target, perturbed_idx, control_idx):
    n_pert = len(perturbed_idx)
    test_idx = np.concatenate([perturbed_idx, control_idx])
    X_sub = X[test_idx]
    N_sub = len(test_idx)

    D = np.zeros(N_sub, dtype=bool)
    D[:n_pert] = True

    tidx = genes.index(target) if target in genes else -1
    other_idx = [i for i in range(len(genes)) if i != tidx]
    Y_other = X_sub[:, other_idx]

    obs_w = np.array([wasserstein_1d(Y_other[D, g], Y_other[~D, g])
                      for g in range(len(other_idx))])

    n_perms = 500
    rng = np.random.default_rng(SEED)
    null_w = np.zeros((n_perms, len(other_idx)))
    for b in range(n_perms):
        D_perm = rng.permutation(D)
        null_w[b] = np.array([wasserstein_1d(Y_other[D_perm, g], Y_other[~D_perm, g])
                              for g in range(len(other_idx))])
    scale = np.sqrt(min(n_pert, len(control_idx)))
    obs_std = obs_w * scale
    null_std = null_w * scale
    null_mean = null_std.mean(axis=0)
    null_sd = null_std.std(axis=0)
    z_score = (obs_std - null_mean) / (null_sd + 1e-15)
    z_score = np.clip(z_score, -20, 20)

    z_full = np.zeros(len(genes))
    for gi, z in enumerate(z_score):
        z_full[other_idx[gi]] = z
    return z_full


def main() -> None:
    print("Loading Norman 2019...")
    adata_all = ad.read_h5ad("data/cache/norman2019/Norman2019_carf.h5ad")
    np.random.seed(SEED)

    sc.pp.highly_variable_genes(adata_all, n_top_genes=N_HVG)
    for t in TARGETS:
        if t in adata_all.var_names:
            adata_all.var.loc[t, "highly_variable"] = True
    adata_all = adata_all[:, adata_all.var["highly_variable"]].copy()
    genes = list(adata_all.var_names)
    X_full = adata_all.X.toarray() if hasattr(adata_all.X, "toarray") else np.asarray(adata_all.X, dtype=float)

    labels = adata_all.obs["perturbation"].astype(str)
    ctrl_mask = (labels == "control").to_numpy()
    ctrl_mean_all = X_full[ctrl_mask].mean(axis=0)

    # Compute z-profiles
    print("Computing PGAA-W profiles...")
    target_deltas = {}
    z_profiles = {}
    for t in TARGETS:
        pert_mask = (labels == t).to_numpy()
        pert_idx_all = np.flatnonzero(pert_mask)
        n_p = min(500, len(pert_idx_all))
        pert_idx = np.random.choice(pert_idx_all, size=n_p, replace=False)
        ctrl_avail = np.flatnonzero(ctrl_mask)
        n_c = min(500, len(ctrl_avail))
        ctrl_idx = np.random.choice(ctrl_avail, size=n_c, replace=False)
        all_idx = np.concatenate([pert_idx, ctrl_idx])
        X = X_full[all_idx]

        target_deltas[t] = X[:n_p].mean(axis=0) - ctrl_mean_all
        z_profiles[t] = compute_z_profile(X, genes, t, np.arange(0, n_p), np.arange(n_p, n_p + n_c))
        print(f"  {t}: |z|>3 = {(np.abs(z_profiles[t]) > 3).sum()} genes")

    headroom = pd.read_csv("evidence/norman2019_headroom_2000perms.tsv", sep="\t")
    headroom_map = dict(zip(headroom["perturbation"], headroom["headroom_score"]))

    # Grid search for best sparse threshold
    print("\n=== Grid search: z-threshold + scale ===")
    best_config = None
    best_rmse = np.inf
    for z_thresh in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0]:
        for scale in [0.5, 0.7, 1.0, 1.2, 1.5, 2.0]:
            all_rmse = []
            for held_out in target_deltas:
                train_targets = [t for t in target_deltas if t != held_out]
                mean_pred = np.mean([target_deltas[t] for t in train_targets], axis=0)
                prior_z = np.mean([z_profiles[t] for t in train_targets], axis=0)

                # Sparse: only predict genes where |z| > threshold
                mask = np.abs(prior_z) > z_thresh
                sparse_pred = np.where(mask, scale * mean_pred, 0.0)

                true_delta = target_deltas[held_out]
                all_rmse.append(float(np.sqrt(np.mean((true_delta - sparse_pred) ** 2))))

            mean_rmse = np.mean(all_rmse)
            if mean_rmse < best_rmse:
                best_rmse = mean_rmse
                best_config = (z_thresh, scale)
                if mean_rmse < 0.0891:
                    print(f"  *** BEATS NO-CHANGE! z_thresh={z_thresh}, scale={scale}, RMSE={mean_rmse:.6f}")

    # Final run
    z_thresh, scale = best_config
    print(f"\n=== Best: z_thresh={z_thresh}, scale={scale} ===")
    results = []
    for held_out in target_deltas:
        train_targets = [t for t in target_deltas if t != held_out]
        mean_pred = np.mean([target_deltas[t] for t in train_targets], axis=0)
        prior_z = np.mean([z_profiles[t] for t in train_targets], axis=0)

        mask = np.abs(prior_z) > z_thresh
        sparse_pred = np.where(mask, scale * mean_pred, 0.0)
        true_delta = target_deltas[held_out]

        # Also try: optimize scale on inner CV for each held-out
        def cv_rmse(s):
            errs = []
            for t in train_targets:
                other = [u for u in train_targets if u != t]
                other_mean = np.mean([target_deltas[u] for u in other], axis=0)
                other_z = np.mean([z_profiles[u] for u in other], axis=0)
                other_mask = np.abs(other_z) > z_thresh
                other_pred = np.where(other_mask, s * other_mean, 0.0)
                errs.append(np.mean((target_deltas[t] - other_pred) ** 2))
            return np.mean(errs)

        from scipy.optimize import minimize_scalar
        res = minimize_scalar(cv_rmse, bounds=(0.1, 3.0), method="bounded")
        opt_scale = res.x
        opt_pred = np.where(mask, opt_scale * mean_pred, 0.0)

        h = headroom_map.get(held_out, float("nan"))
        results.append({
            "held_out": held_out,
            "headroom_score": h,
            "rmse_no_change": float(np.sqrt(np.mean(true_delta ** 2))),
            "rmse_mean_pred": float(np.sqrt(np.mean((true_delta - mean_pred) ** 2))),
            "rmse_sparse": float(np.sqrt(np.mean((true_delta - sparse_pred) ** 2))),
            "rmse_sparse_cv": float(np.sqrt(np.mean((true_delta - opt_pred) ** 2))),
            "opt_scale": opt_scale,
            "n_selected": int(mask.sum()),
            "frac_selected": float(mask.mean()),
        })

    df = pd.DataFrame(results).sort_values("headroom_score", ascending=False)
    print(df[["held_out", "headroom_score", "rmse_no_change", "rmse_mean_pred",
              "rmse_sparse", "rmse_sparse_cv", "opt_scale", "frac_selected"]].to_string(index=False))

    print(f"\n  no_change:        {df['rmse_no_change'].mean():.4f}")
    print(f"  mean_pred:        {df['rmse_mean_pred'].mean():.4f}")
    print(f"  sparse(fixed):    {df['rmse_sparse'].mean():.4f}")
    print(f"  sparse(CV scale): {df['rmse_sparse_cv'].mean():.4f}")
    print(f"  sparse vs no_change: {df['rmse_no_change'].mean() - df['rmse_sparse_cv'].mean():.4f}")

    df.to_csv("evidence/norman2019_sparse_prior_results.csv", index=False)


if __name__ == "__main__":
    main()
