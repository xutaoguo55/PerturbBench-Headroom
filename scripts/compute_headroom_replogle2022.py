"""Compute PGAA headroom on Replogle 2022 K562 essential top perturbations."""
from __future__ import annotations

import argparse
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc

from pgaa.core.prt import prt_s1_test
from pgaa.core.prt_s2 import s2_test
from perturbshift_uq.pgaa_bridge import PGAAResult, aggregate_unit_headroom


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--h5ad", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--n-perms-s1", type=int, default=2000)
    parser.add_argument("--n-bins-s2", type=int, default=20)
    parser.add_argument("--n-top", type=int, default=10, help="Number of top perturbations")
    parser.add_argument("--max-cells", type=int, default=500)
    parser.add_argument("--n-ctrl", type=int, default=500)
    parser.add_argument("--n-hvg", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    np.random.seed(args.seed)

    print("Loading Replogle 2022...")
    adata_all = ad.read_h5ad(args.h5ad)
    print(f"  shape: {adata_all.shape}")

    # Identify single-gene perturbations (no + in name, not control)
    pc = adata_all.obs["perturbation"].astype(str).value_counts()
    single = [p for p in pc.index if "+" not in p and p.lower() != "control" and pc[p] >= 30]
    top_targets = sorted(single, key=lambda x: -pc[x])[:args.n_top]
    print(f"  single-gene: {len(single)}, top {args.n_top} selected")
    for t in top_targets:
        print(f"    {t}: {pc[t]} cells")

    # Preprocess once: HVG
    print("Selecting HVGs...")
    sc.pp.highly_variable_genes(adata_all, n_top_genes=args.n_hvg)
    for t in top_targets:
        if t in adata_all.var_names:
            adata_all.var.loc[t, "highly_variable"] = True

    adata_hvg = adata_all[:, adata_all.var["highly_variable"]].copy()
    X_all = adata_hvg.X.toarray() if hasattr(adata_hvg.X, "toarray") else np.asarray(adata_hvg.X, dtype=float)
    genes = list(adata_hvg.var_names)
    print(f"  HVG shape: {adata_hvg.shape}")

    ctrl_mask = (adata_all.obs["perturbation"].astype(str) == "control").to_numpy()
    ctrl_available = np.flatnonzero(ctrl_mask)

    rows: list[dict[str, object]] = []
    for target in top_targets:
        print(f"\n=== {target} ({pc[target]} cells) ===")
        pert_mask = (adata_all.obs["perturbation"].astype(str) == target).to_numpy()
        pert_idx_all = np.flatnonzero(pert_mask)
        if len(pert_idx_all) > args.max_cells:
            pert_idx_all = np.random.choice(pert_idx_all, size=args.max_cells, replace=False)
        ctrl_idx_all = np.random.choice(ctrl_available,
                                         size=min(args.n_ctrl, len(ctrl_available)),
                                         replace=False)
        all_idx = np.concatenate([pert_idx_all, ctrl_idx_all])
        n_pert = len(pert_idx_all)
        perturbed_idx = np.arange(0, n_pert)
        control_idx = np.arange(n_pert, len(all_idx))
        X = X_all[all_idx]

        print(f"  {n_pert} perturbed + {len(ctrl_idx_all)} control, "
              f"running PGAA-W ({args.n_perms_s1} perms)...")
        s1 = prt_s1_test(X, genes, target=target,
                         perturbed_idx=perturbed_idx, control_idx=control_idx,
                         n_perms=args.n_perms_s1, random_state=args.seed)
        s2 = s2_test(X, genes, target=target,
                     perturbed_idx=perturbed_idx, control_idx=control_idx,
                     n_bins=args.n_bins_s2)

        result = PGAAResult(target_gene=target, perturbation=target, s1=s1, s2=s2)
        summary = aggregate_unit_headroom(result, top_k=50)
        summary["perturbation"] = target
        summary["target_gene"] = target
        summary["dataset_id"] = "ReplogleWeissman2022_K562_essential"
        summary["n_cells"] = len(all_idx)
        summary["n_genes"] = len(genes)
        rows.append(summary)
        print(f"  headroom={summary['headroom_score']:.4f}, pi0_s1={summary['pi0_s1']:.4f}")

    df = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, sep="\t", index=False)
    print(f"\nWrote {args.output}")
    print(df[["perturbation", "headroom_score", "pi0_s1"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
