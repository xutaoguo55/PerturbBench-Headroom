"""Compute PGAA headroom on Norman 2019 key perturbations.

Optimized version: preprocess once, then subselect per target.
Norman 2019 data is already log-normalized, so skip re-normalization.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc

from pgaa.core.prt import prt_s1_test
from pgaa.core.prt_s2 import s2_test


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--h5ad", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--n-perms-s1", type=int, default=500)
    parser.add_argument("--n-bins-s2", type=int, default=20)
    parser.add_argument("--targets", type=str, default="CEBPE,KLF1,BAK1,SLC4A1,DUSP9,CBL")
    parser.add_argument("--n-hvg", type=int, default=1000)
    parser.add_argument("--max-cells", type=int, default=500)
    parser.add_argument("--n-ctrl", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    np.random.seed(args.seed)
    targets = [t.strip() for t in args.targets.split(",")]

    print("Loading Norman 2019...")
    adata_all = ad.read_h5ad(args.h5ad)
    print(f"  shape: {adata_all.shape}, already log-transformed: {adata_all.raw is not None}")

    # Preprocess once: select HVGs globally
    print("Selecting HVGs...")
    sc.pp.highly_variable_genes(adata_all, n_top_genes=args.n_hvg)
    # Force key targets into HVG set
    for t in targets:
        if t in adata_all.var_names:
            adata_all.var.loc[t, "highly_variable"] = True

    adata_hvg = adata_all[:, adata_all.var["highly_variable"]].copy()
    X_all = adata_hvg.X.toarray() if hasattr(adata_hvg.X, "toarray") else np.asarray(adata_hvg.X, dtype=float)
    genes = list(adata_hvg.var_names)
    print(f"  HVG shape: {adata_hvg.shape}")

    pc = adata_all.obs["perturbation"].value_counts()
    ctrl_cells = adata_all.obs["perturbation"].astype(str) == "control"
    ctrl_indices_in_hvg = np.flatnonzero(ctrl_cells.to_numpy())

    rows: list[dict[str, object]] = []
    for target in targets:
        if target not in pc.index:
            print(f"  {target}: not in perturbations, skip")
            continue
        print(f"\n=== {target} ({pc[target]} cells) ===")

        pert_mask = (adata_all.obs["perturbation"].astype(str) == target).to_numpy()
        pert_idx_all = np.flatnonzero(pert_mask)

        # Downsample perturbed cells
        if len(pert_idx_all) > args.max_cells:
            pert_idx_all = np.random.choice(pert_idx_all, size=args.max_cells, replace=False)

        # Downsample control cells
        ctrl_available = np.flatnonzero(ctrl_cells.to_numpy())
        if len(ctrl_available) > args.n_ctrl:
            ctrl_idx_all = np.random.choice(ctrl_available, size=args.n_ctrl, replace=False)
        else:
            ctrl_idx_all = ctrl_available

        # Map to HVG index space (use the original adata_all index)
        all_idx = np.concatenate([pert_idx_all, ctrl_idx_all])
        n_pert = len(pert_idx_all)

        # PGAA needs cell indices within the test subset
        perturbed_idx = np.arange(0, n_pert)
        control_idx = np.arange(n_pert, len(all_idx))

        X = X_all[all_idx]
        D = np.zeros(len(all_idx), dtype=bool)
        D[:n_pert] = True

        print(f"  {n_pert} perturbed + {len(ctrl_idx_all)} control, "
              f"running PGAA-W ({args.n_perms_s1} perms)...")

        s1 = prt_s1_test(
            X, genes, target=target,
            perturbed_idx=perturbed_idx,
            control_idx=control_idx,
            n_perms=args.n_perms_s1,
            random_state=args.seed,
        )
        s2 = s2_test(
            X, genes, target=target,
            perturbed_idx=perturbed_idx,
            control_idx=control_idx,
            n_bins=args.n_bins_s2,
        )

        from perturbshift_uq.pgaa_bridge import PGAAResult, aggregate_unit_headroom
        result = PGAAResult(target_gene=target, perturbation=target, s1=s1, s2=s2)
        summary = aggregate_unit_headroom(result, top_k=50)
        summary["perturbation"] = target
        summary["target_gene"] = target
        summary["dataset_id"] = "NormanWeissman2019_K562_CRISPRa"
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
