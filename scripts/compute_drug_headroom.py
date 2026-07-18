"""Batch PGAA headroom for drug perturbation datasets.

Drug perturbations require a different target strategy than CRISPR:
osimertinib → EGFR, crizotinib → MET, others → ACTB (placeholder).
"""
from __future__ import annotations

import anndata
import numpy as np
import pandas as pd
import scanpy as sc
from pgaa.core.prt import prt_s1_test
from pgaa.core.prt_s2 import s2_test

from perturbshift_uq.pgaa_bridge import PGAAResult, aggregate_unit_headroom

SEED = 42
N_HVG = 1000
N_PERMS = 500

DRUG_TARGET_MAP = {
    "osimertinib": "EGFR",
    "crizotinib": "MET",
    "osimertinib+crizotinib": "EGFR",
}

def compute_headroom(adata, perturbation, target_gene, n_perms=N_PERMS):
    """Compute PGAA headroom for one perturbation."""
    labels = adata.obs["perturbation"].astype(str)
    pert_mask = (labels == perturbation).to_numpy()
    ctrl_mask = (labels == "control").to_numpy()

    pert_idx = np.flatnonzero(pert_mask)
    ctrl_idx = np.flatnonzero(ctrl_mask)

    n_p = min(500, len(pert_idx))
    n_c = min(500, len(ctrl_idx))
    pert_idx = np.random.choice(pert_idx, size=n_p, replace=False)
    ctrl_idx = np.random.choice(ctrl_idx, size=n_c, replace=False)

    all_idx = np.concatenate([pert_idx, ctrl_idx])
    X = adata.X[all_idx]
    if hasattr(X, "toarray"):
        X = X.toarray()
    X = np.asarray(X, dtype=float)
    genes = list(adata.var_names)

    perturbed_idx = np.arange(n_p)
    control_idx = np.arange(n_p, n_p + n_c)

    s1 = prt_s1_test(X, genes, target=target_gene,
                     perturbed_idx=perturbed_idx, control_idx=control_idx,
                     n_perms=n_perms, random_state=SEED)
    s2 = s2_test(X, genes, target=target_gene,
                 perturbed_idx=perturbed_idx, control_idx=control_idx,
                 n_bins=20)

    result = PGAAResult(target_gene=target_gene, perturbation=perturbation, s1=s1, s2=s2)
    return aggregate_unit_headroom(result, top_k=50)


def main():
    np.random.seed(SEED)
    datasets = [
        {
            "name": "AissaBenevolenskaya2021_PC9_drug",
            "path": (
                "data/cache/AissaBenevolenskaya2021_PC9_drug/"
                "scPerturb-1.3-zenodo-10044268/AissaBenevolenskaya2021.h5ad"
            ),
            "perturbations": ["osimertinib", "crizotinib", "osimertinib+crizotinib"],
        },
        {
            "name": "SciPlex3_A549_drug",
            "path": "data/cache/SciPlex3_A549_drug/zenodo-14638780-v1/sciplex3_A549.h5ad",
            "perturbations": None,  # Use top N by cell count
        },
    ]

    all_rows = []

    for ds in datasets:
        print(f"\n{'='*60}")
        print(f"Dataset: {ds['name']}")
        print(f"{'='*60}")

        adata = anndata.read_h5ad(ds["path"])
        print(f"  shape: {adata.shape}")

        # Preprocess
        sc.pp.normalize_total(adata, target_sum=1e4)
        sc.pp.log1p(adata)
        sc.pp.highly_variable_genes(adata, n_top_genes=N_HVG)

        # Force drug targets + ACTB into HVG
        force_genes = set(DRUG_TARGET_MAP.values()) | {"ACTB", "GAPDH"}
        for g in force_genes:
            if g in adata.var_names:
                adata.var.loc[g, "highly_variable"] = True

        adata = adata[:, adata.var["highly_variable"]].copy()
        print(f"  HVG shape: {adata.shape}")

        # Determine perturbations
        if ds["perturbations"] is None:
            # SciPlex3: top 10 by cell count
            pc = adata.obs["perturbation"].value_counts()
            perts = [p for p in pc.index if p != "control" and pc[p] >= 30][:10]
        else:
            perts = ds["perturbations"]

        for pert in perts:
            print(f"\n  {pert}...")
            target = DRUG_TARGET_MAP.get(pert, "ACTB")
            if target not in adata.var_names:
                target = "GAPDH"
            if target not in adata.var_names:
                target = adata.var_names[0]

            n_cells = int((adata.obs["perturbation"].astype(str) == pert).sum())
            print(f"    target={target}, n_cells={n_cells}")

            summary = compute_headroom(adata, pert, target)
            summary["perturbation"] = pert
            summary["target_gene"] = target
            summary["dataset_id"] = ds["name"]
            summary["n_cells"] = n_cells
            summary["n_genes"] = len(adata.var_names)
            all_rows.append(summary)
            print(f"    headroom={summary['headroom_score']:.4f}, pi0_s1={summary['pi0_s1']:.4f}")

    df = pd.DataFrame(all_rows)
    df.to_csv("evidence/drug_headroom_2000perms.tsv", sep="\t", index=False)
    print(f"\nWrote evidence/drug_headroom_2000perms.tsv ({len(df)} perturbations)")
    print(df[["perturbation", "headroom_score", "pi0_s1", "dataset_id"]].to_string(index=False))


if __name__ == "__main__":
    main()
