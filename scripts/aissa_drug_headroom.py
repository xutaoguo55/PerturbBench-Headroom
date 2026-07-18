"""Quick Aissa drug headroom: 3 perturbations only."""
import anndata
import numpy as np
import pandas as pd
import scanpy as sc
from pgaa.core.prt import prt_s1_test
from pgaa.core.prt_s2 import s2_test

from perturbshift_uq.pgaa_bridge import PGAAResult, aggregate_unit_headroom

SEED = 42
p = (
    "data/cache/AissaBenevolenskaya2021_PC9_drug/"
    "scPerturb-1.3-zenodo-10044268/AissaBenevolenskaya2021.h5ad"
)
print("Loading Aissa...")
a = anndata.read_h5ad(p)
sc.pp.normalize_total(a, target_sum=1e4)
sc.pp.log1p(a)
sc.pp.highly_variable_genes(a, n_top_genes=1000)
for g in ["EGFR", "MET", "ACTB", "GAPDH"]:
    if g in a.var_names:
        a.var.loc[g, "highly_variable"] = True
a = a[:, a.var["highly_variable"]].copy()
print(f"  shape: {a.shape}")

drug_target = {"osimertinib": "EGFR", "crizotinib": "MET", "osimertinib+crizotinib": "EGFR"}
rows = []
labels = a.obs["perturbation"].astype(str)
ctrl_idx_all = np.flatnonzero((labels == "control").to_numpy())

for pert, target in drug_target.items():
    print(f"\n  {pert} -> {target}...")
    pert_mask = (labels == pert).to_numpy()
    pert_idx = np.flatnonzero(pert_mask)
    n_p = min(500, len(pert_idx))
    pert_idx = np.random.choice(pert_idx, size=n_p, replace=False)
    n_c = min(500, len(ctrl_idx_all))
    ctrl_idx = np.random.choice(ctrl_idx_all, size=n_c, replace=False)

    all_idx = np.concatenate([pert_idx, ctrl_idx])
    X = a.X[all_idx]
    if hasattr(X, "toarray"):
        X = X.toarray()
    X = np.asarray(X, dtype=float)
    genes = list(a.var_names)

    s1 = prt_s1_test(X, genes, target=target, perturbed_idx=np.arange(n_p),
                     control_idx=np.arange(n_p, n_p+n_c), n_perms=500, random_state=SEED)
    s2 = s2_test(X, genes, target=target, perturbed_idx=np.arange(n_p),
                 control_idx=np.arange(n_p, n_p+n_c), n_bins=20)

    result = PGAAResult(target_gene=target, perturbation=pert, s1=s1, s2=s2)
    summary = aggregate_unit_headroom(result, top_k=50)
    summary["perturbation"] = pert
    summary["target_gene"] = target
    summary["dataset_id"] = "AissaBenevolenskaya2021_PC9_drug"
    summary["n_cells"] = int(pert_mask.sum())
    summary["n_genes"] = len(genes)
    rows.append(summary)
    print(f"    headroom={summary['headroom_score']:.4f}, pi0_s1={summary['pi0_s1']:.4f}")

df = pd.DataFrame(rows)
df.to_csv("evidence/aissa_drug_headroom.tsv", sep="\t", index=False)
print("\nWrote evidence/aissa_drug_headroom.tsv")
print(df[["perturbation","headroom_score","pi0_s1","dataset_id"]].to_string(index=False))
