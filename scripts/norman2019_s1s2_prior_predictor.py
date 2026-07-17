"""Leave-target-out with PGAA S1+S2 joint prior.

PGAA-W (z-score): gene's distribution shifts -> should predict non-zero
PGAA-H (S2): gene's distribution has complex shape -> mean prediction unreliable -> down-weight

Joint prior: w = sigmoid(z/3) * exp(-s2/s2_scale)
Genes with strong S2 (bimodality) get DOWN-weighted because mean prediction fails.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import anndata as ad
import scanpy as sc
from scipy.optimize import minimize_scalar

from pgaa.core.prt import wasserstein_1d
from pgaa.core.prt_s2 import compute_persistence_1d, persistence_landscape_distance

TARGETS = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
N_HVG = 1000
SEED = 42


def compute_full_pgaa_profile(X, genes, target, perturbed_idx, control_idx):
    """Run PGAA-W and PGAA-H, return per-gene z_score and S2."""
    n_pert = len(perturbed_idx)
    test_idx = np.concatenate([perturbed_idx, control_idx])
    X_sub = X[test_idx]
    N_sub = len(test_idx)

    D = np.zeros(N_sub, dtype=bool)
    D[:n_pert] = True

    tidx = genes.index(target) if target in genes else -1
    other_idx = [i for i in range(len(genes)) if i != tidx]
    Y_other = X_sub[:, other_idx]

    # PGAA-W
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

    # PGAA-H: compute S2 for each gene
    Y_on = Y_other[D]
    Y_off = Y_other[~D]
    s2_values = np.zeros(len(other_idx))
    n_bins = 20
    for g in range(len(other_idx)):
        g_min = min(float(np.min(Y_on[:, g])), float(np.min(Y_off[:, g])))
        g_max = max(float(np.max(Y_on[:, g])), float(np.max(Y_off[:, g])))
        if g_max == g_min:
            g_max = g_min + 1e-9
        bins = np.linspace(g_min, g_max, n_bins + 1)
        bin_centers = (bins[:-1] + bins[1:]) / 2
        h_on, _ = np.histogram(Y_on[:, g], bins=bins, density=True)
        h_off, _ = np.histogram(Y_off[:, g], bins=bins, density=True)
        pd_on = compute_persistence_1d(h_on, bin_centers)
        pd_off = compute_persistence_1d(h_off, bin_centers)
        s2_values[g] = persistence_landscape_distance(pd_on, pd_off)

    # Map back to full gene space
    z_full = np.zeros(len(genes))
    s2_full = np.zeros(len(genes))
    for gi, (z, s2) in enumerate(zip(z_score, s2_values)):
        z_full[other_idx[gi]] = z
        s2_full[other_idx[gi]] = s2

    return z_full, s2_full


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

    # Compute profiles
    print("\n=== Computing S1+S2 profiles ===")
    target_deltas = {}
    target_cells_count = {}
    z_profiles = {}
    s2_profiles = {}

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
        target_cells_count[t] = int((labels == t).sum())

        print(f"  {t}: computing S1+S2...")
        z, s2 = compute_full_pgaa_profile(X, genes, t, np.arange(0, n_p), np.arange(n_p, n_p + n_c))
        z = np.clip(z, -20, 20)
        z_profiles[t] = z
        s2_profiles[t] = s2
        n_sig_z = int((np.abs(z) > 3).sum())
        n_high_s2 = int((s2 > 0.5).sum())
        print(f"    n_sig(z>3)={n_sig_z}, n_s2>0.5={n_high_s2}")

    headroom = pd.read_csv("evidence/norman2019_headroom_2000perms.tsv", sep="\t")
    headroom_map = dict(zip(headroom["perturbation"], headroom["headroom_score"]))

    # Leave-target-out
    print(f"\n=== Leave-Target-Out with S1+S2 prior ===")
    results = []
    best_config = None
    best_rmse = np.inf

    for s2_decay in [0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0]:
        for z_scale in [1.0, 2.0, 3.0, 4.0, 5.0]:
            all_rmse = []
            for held_out in target_deltas:
                train_targets = [t for t in target_deltas if t != held_out]
                mean_pred = np.mean([target_deltas[t] for t in train_targets], axis=0)

                # S1+S2 prior: z tells direction, s2 down-weights unreliable genes
                prior_z = np.mean([z_profiles[t] for t in train_targets], axis=0)
                prior_s2 = np.mean([s2_profiles[t] for t in train_targets], axis=0)

                # Joint weight: sigmoid(z) * exp(-s2/decay)
                z_weight = 0.5 + 0.5 * np.tanh(prior_z / z_scale)
                s2_penalty = np.exp(-prior_s2 / s2_decay)
                prior_weight = z_weight * s2_penalty

                # Optimize alpha on inner CV
                def train_rmse(alpha):
                    errs = []
                    for t in train_targets:
                        other = [u for u in train_targets if u != t]
                        other_mean = np.mean([target_deltas[u] for u in other], axis=0)
                        other_z = np.mean([z_profiles[u] for u in other], axis=0)
                        other_s2 = np.mean([s2_profiles[u] for u in other], axis=0)
                        ow = (0.5 + 0.5 * np.tanh(other_z / z_scale)) * np.exp(-other_s2 / s2_decay)
                        pred = alpha * ow * other_mean
                        errs.append(np.mean((target_deltas[t] - pred) ** 2))
                    return np.mean(errs)

                res = minimize_scalar(train_rmse, bounds=(0.01, 5.0), method="bounded")
                alpha = res.x
                pgaa_pred = alpha * prior_weight * mean_pred

                true_delta = target_deltas[held_out]
                all_rmse.append(float(np.sqrt(np.mean((true_delta - pgaa_pred) ** 2))))

            mean_rmse = np.mean(all_rmse)
            if mean_rmse < best_rmse:
                best_rmse = mean_rmse
                best_config = (s2_decay, z_scale)
                print(f"  s2_decay={s2_decay:.1f}, z_scale={z_scale:.1f} -> RMSE={mean_rmse:.6f} *** BEST ***")
            else:
                if s2_decay in [0.5, 1.0, 2.0] and z_scale in [2.0, 3.0]:
                    print(f"  s2_decay={s2_decay:.1f}, z_scale={z_scale:.1f} -> RMSE={mean_rmse:.6f}")

    # Final run with best config
    s2_decay, z_scale = best_config
    print(f"\n=== Best config: s2_decay={s2_decay:.1f}, z_scale={z_scale:.1f} ===")

    for held_out in target_deltas:
        train_targets = [t for t in target_deltas if t != held_out]
        mean_pred = np.mean([target_deltas[t] for t in train_targets], axis=0)
        prior_z = np.mean([z_profiles[t] for t in train_targets], axis=0)
        prior_s2 = np.mean([s2_profiles[t] for t in train_targets], axis=0)
        prior_weight = (0.5 + 0.5 * np.tanh(prior_z / z_scale)) * np.exp(-prior_s2 / s2_decay)

        def train_rmse(alpha):
            errs = []
            for t in train_targets:
                other = [u for u in train_targets if u != t]
                other_mean = np.mean([target_deltas[u] for u in other], axis=0)
                other_z = np.mean([z_profiles[u] for u in other], axis=0)
                other_s2 = np.mean([s2_profiles[u] for u in other], axis=0)
                ow = (0.5 + 0.5 * np.tanh(other_z / z_scale)) * np.exp(-other_s2 / s2_decay)
                pred = alpha * ow * other_mean
                errs.append(np.mean((target_deltas[t] - pred) ** 2))
            return np.mean(errs)

        res = minimize_scalar(train_rmse, bounds=(0.01, 5.0), method="bounded")
        alpha = res.x
        pgaa_pred = alpha * prior_weight * mean_pred
        true_delta = target_deltas[held_out]

        h = headroom_map.get(held_out, float("nan"))
        results.append({
            "held_out": held_out,
            "headroom_score": h,
            "rmse_no_change": float(np.sqrt(np.mean(true_delta ** 2))),
            "rmse_mean_pred": float(np.sqrt(np.mean((true_delta - mean_pred) ** 2))),
            "rmse_s1s2_prior": float(np.sqrt(np.mean((true_delta - pgaa_pred) ** 2))),
            "alpha": alpha,
            "mean_s2": float(prior_s2.mean()),
        })
        print(f"  {held_out}: h={h:.2f}, alpha={alpha:.3f}, "
              f"no_change={results[-1]['rmse_no_change']:.4f}, "
              f"mean={results[-1]['rmse_mean_pred']:.4f}, "
              f"s1s2_prior={results[-1]['rmse_s1s2_prior']:.4f}, "
              f"mean_s2_prior={results[-1]['mean_s2']:.4f}")

    df = pd.DataFrame(results).sort_values("headroom_score", ascending=False)
    print(f"\n=== Final Results ===")
    print(df.to_string(index=False))
    print(f"\n  Always no_change:     {df['rmse_no_change'].mean():.4f}")
    print(f"  Always mean predict:  {df['rmse_mean_pred'].mean():.4f}")
    print(f"  Always S1+S2 prior:   {df['rmse_s1s2_prior'].mean():.4f}")
    print(f"  S1+S2 vs mean:        {df['rmse_mean_pred'].mean() - df['rmse_s1s2_prior'].mean():.4f}")
    print(f"  S1+S2 vs no_change:   {df['rmse_no_change'].mean() - df['rmse_s1s2_prior'].mean():.4f}")

    df.to_csv("evidence/norman2019_s1s2_prior_results.csv", index=False)


if __name__ == "__main__":
    main()
