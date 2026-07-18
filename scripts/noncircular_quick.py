"""Quick non-circular gene ranking with 100 perms."""
import numpy as np, pandas as pd, anndata, scanpy as sc
from pgaa.core.prt import wasserstein_1d
from sklearn.metrics import roc_auc_score, average_precision_score
from scipy.stats import ttest_rel

TARGETS = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
SEEDS = [42, 123, 456]
N_HVG, N_PERMS = 1000, 100

print("Loading...")
a = anndata.read_h5ad("data/cache/norman2019/Norman2019_carf.h5ad")
sc.pp.highly_variable_genes(a, n_top_genes=N_HVG)
for t in TARGETS:
    if t in a.var_names: a.var.loc[t, "highly_variable"] = True
a = a[:, a.var["highly_variable"]].copy()
genes = list(a.var_names)
X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X, dtype=float)
labels = a.obs["perturbation"].astype(str)
cmask = (labels == "control").to_numpy()
ng = len(genes)

def compute_z(Xs, genes, target, pidx, cidx, seed):
    n_pert = len(pidx); ti = np.concatenate([pidx, cidx])
    Xsub = Xs[ti]; N = len(ti)
    D = np.zeros(N, dtype=bool); D[:n_pert] = True
    tidx = genes.index(target) if target in genes else -1
    oi = [i for i in range(len(genes)) if i != tidx]
    Yo = Xsub[:, oi]
    ow = np.array([wasserstein_1d(Yo[D,g], Yo[~D,g]) for g in range(len(oi))])
    rng = np.random.default_rng(seed); nw = np.zeros((N_PERMS, len(oi)))
    for b in range(N_PERMS):
        nw[b] = np.array([wasserstein_1d(Yo[rng.permutation(D),g], Yo[~rng.permutation(D),g]) for g in range(len(oi))])
    sc = np.sqrt(min(n_pert, len(cidx)))
    z = (ow*sc - (nw*sc).mean(0)) / (nw*sc).std(0).clip(1e-15)
    z = np.clip(z, -20, 20)
    zf = np.zeros(len(genes))
    for gi, zv in enumerate(z): zf[oi[gi]] = zv
    return zf

all_rows = []
for seed in SEEDS:
    np.random.seed(seed)
    for held_out in TARGETS:
        trains = [t for t in TARGETS if t != held_out]
        pert_idx = np.flatnonzero((labels == held_out).to_numpy())
        ctrl_idx = np.flatnonzero(cmask)
        ndp, ndc = len(pert_idx)//2, len(ctrl_idx)//2
        dp = np.random.choice(pert_idx, ndp, replace=False)
        dc = np.random.choice(ctrl_idx, ndc, replace=False)
        disc_delta = X[dp].mean(0) - X[dc].mean(0)
        if held_out in genes: disc_delta[genes.index(held_out)] = 0
        k = max(10, ng//10)
        thresh = np.sort(np.abs(disc_delta))[-k]
        responsive = (np.abs(disc_delta) >= thresh).astype(int)
        if responsive.sum() < 3 or (1-responsive).sum() < 3: continue
        zprofs = {}
        for t in trains:
            pm = (labels == t).to_numpy(); pia = np.flatnonzero(pm)
            pia = np.random.choice(pia, min(500, len(pia)), replace=False)
            ca = np.random.choice(ctrl_idx, min(500, len(ctrl_idx)), replace=False)
            zprofs[t] = compute_z(X, genes, t, np.arange(len(pia)), np.arange(len(pia), len(pia)+len(ca)), seed)
        pz = np.abs(np.mean([zprofs[t] for t in trains], axis=0))
        td = []
        for t in trains:
            tm = (labels == t).to_numpy(); tia = np.flatnonzero(tm)
            tia = np.random.choice(tia, min(500, len(tia)), replace=False)
            ca2 = np.random.choice(ctrl_idx, min(500, len(ctrl_idx)), replace=False)
            td.append(X[tia].mean(0) - X[ca2].mean(0))
        mp = np.abs(np.mean(td, axis=0))
        if held_out in genes: mp[genes.index(held_out)] = 0
        for method, scores in [("PGAA-z", pz), ("mean_delta", mp)]:
            all_rows.append({"seed":seed, "held_out":held_out, "method":method,
                "auroc":roc_auc_score(responsive, scores),
                "ap":average_precision_score(responsive, scores),
                "precision_at_k":responsive[np.argsort(-scores)[:k]].mean(),
                "enrichment":responsive[np.argsort(-scores)[:k]].mean()/(responsive.mean()+1e-10), "k":k})

df = pd.DataFrame(all_rows)
print(f"\nNon-circular gene ranking ({len(df)} evaluations, {len(SEEDS)} seeds)")
for method in ["PGAA-z", "mean_delta"]:
    sub = df[df["method"]==method]
    print(f"{method}: AUROC={sub['auroc'].mean():.3f}±{sub['auroc'].std():.3f}, AP={sub['ap'].mean():.3f}, P@k={sub['precision_at_k'].mean():.3f} ({sub['enrichment'].mean():.1f}x)")
pgaa = df[df["method"]=="PGAA-z"]; bl = df[df["method"]=="mean_delta"]
merged = pgaa.merge(bl, on=["seed","held_out"], suffixes=("_p","_b"))
t, p = ttest_rel(merged["auroc_p"], merged["auroc_b"])
print(f"PGAA vs baseline: delta={merged['auroc_p'].mean()-merged['auroc_b'].mean():+.3f}, p={p:.4f}")
old = pd.read_csv("evidence/gene_ranking_results.csv")
print(f"Circular AUROC: {old[old['method']=='PGAA-z']['auroc'].mean():.3f}, Non-circular: {pgaa['auroc'].mean():.3f}")
df.to_csv("evidence/noncircular_gene_ranking.csv", index=False)
print("Wrote evidence/noncircular_gene_ranking.csv")
