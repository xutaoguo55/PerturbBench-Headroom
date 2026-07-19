"""Fast non-circular gene ranking: pre-compute PGAA profiles once, then evaluate."""
import numpy as np, pandas as pd, anndata, scanpy as sc
from pgaa.core.prt import wasserstein_1d
from sklearn.metrics import roc_auc_score, average_precision_score
from scipy.stats import ttest_rel

TARGETS = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
SEEDS = [42, 123, 456]
N_HVG, N_PERMS = 1000, 100

print("Loading Norman 2019...")
a = anndata.read_h5ad("data/cache/norman2019/Norman2019_carf.h5ad")
sc.pp.highly_variable_genes(a, n_top_genes=N_HVG)
for t in TARGETS:
    if t in a.var_names: a.var.loc[t, "highly_variable"] = True
a = a[:, a.var["highly_variable"]].copy()
genes = list(a.var_names)
X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X, dtype=float)
labels = a.obs["perturbation"].astype(str)
cmask = (labels == "control").to_numpy()
ctrl_idx = np.flatnonzero(cmask)
ng = len(genes)

# Step 1: Pre-compute PGAA profiles for ALL targets (6 computations, not 108)
print("Pre-computing PGAA profiles for all 6 targets...")
ALL_PROFILES = {}
for t in TARGETS:
    print(f"  {t}...")
    pm = (labels == t).to_numpy(); pia = np.flatnonzero(pm)
    n_p = min(500, len(pia))
    pia = np.random.choice(pia, size=n_p, replace=False)
    ca = np.random.choice(ctrl_idx, min(500, len(ctrl_idx)), replace=False)
    all_idx = np.concatenate([pia, ca])
    Xsub = X[all_idx]; N = len(all_idx)
    D = np.zeros(N, dtype=bool); D[:n_p] = True
    tidx = genes.index(t) if t in genes else -1
    oi = [i for i in range(ng) if i != tidx]
    Yo = Xsub[:, oi]
    ow = np.array([wasserstein_1d(Yo[D,g], Yo[~D,g]) for g in range(len(oi))])
    rng = np.random.default_rng(42)
    nw = np.zeros((N_PERMS, len(oi)))
    for b in range(N_PERMS):
        Dp = rng.permutation(D)
        nw[b] = np.array([wasserstein_1d(Yo[Dp,g], Yo[~Dp,g]) for g in range(len(oi))])
        if b % 25 == 0: print(f"    perm {b}/{N_PERMS}")
    sc_v = np.sqrt(min(n_p, n_p))
    z = (ow*sc_v - (nw*sc_v).mean(0)) / (nw*sc_v).std(0).clip(1e-15)
    z = np.clip(z, -20, 20)
    zf = np.zeros(ng)
    for gi, zv in enumerate(z): zf[oi[gi]] = zv
    ALL_PROFILES[t] = zf
    print(f"    done: n_sig(|z|>3)={(np.abs(zf)>3).sum()}")

# Step 2: For each held-out × seed, split discovery/validation and evaluate
all_rows = []
for seed in SEEDS:
    np.random.seed(seed)
    for held_out in TARGETS:
        trains = [t for t in TARGETS if t != held_out]
        # PGAA prior from training targets only
        pz = np.abs(np.mean([ALL_PROFILES[t] for t in trains], axis=0))

        # Baseline from training targets only
        train_deltas = []
        for t in trains:
            tm = (labels == t).to_numpy(); tia = np.flatnonzero(tm)
            tia = np.random.choice(tia, min(500, len(tia)), replace=False)
            ca2 = np.random.choice(ctrl_idx, min(500, len(ctrl_idx)), replace=False)
            train_deltas.append(X[tia].mean(0) - X[ca2].mean(0))
        mp = np.abs(np.mean(train_deltas, axis=0))
        if held_out in genes: mp[genes.index(held_out)] = 0

        # DISCOVERY split: 50/50 on held-out's cells
        pert_idx = np.flatnonzero((labels == held_out).to_numpy())
        ndp = len(pert_idx)//2; ndc = len(ctrl_idx)//2
        dp = np.random.choice(pert_idx, ndp, replace=False)
        dc = np.random.choice(ctrl_idx, ndc, replace=False)
        disc_delta = X[dp].mean(0) - X[dc].mean(0)
        if held_out in genes: disc_delta[genes.index(held_out)] = 0
        k = max(10, ng//10)
        thresh = np.sort(np.abs(disc_delta))[-k]
        responsive = (np.abs(disc_delta) >= thresh).astype(int)
        if responsive.sum() < 3 or (1-responsive).sum() < 3: continue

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
    print(f"{method}: AUROC={sub['auroc'].mean():.3f}±{sub['auroc'].std():.3f}, AP={sub['ap'].mean():.3f}")

pgaa = df[df["method"]=="PGAA-z"]; bl = df[df["method"]=="mean_delta"]
merged = pgaa.merge(bl, on=["seed","held_out"], suffixes=("_p","_b"))
t, p = ttest_rel(merged["auroc_p"], merged["auroc_b"])
print(f"PGAA vs baseline AUROC: delta={merged['auroc_p'].mean()-merged['auroc_b'].mean():+.3f}, p={p:.4f}")

old = pd.read_csv("evidence/gene_ranking_results.csv")
print(f"\nCircular: PGAA AUROC={old[old['method']=='PGAA-z']['auroc'].mean():.3f}")
print(f"Non-circular: PGAA AUROC={pgaa['auroc'].mean():.3f}")
print(f"Non-circular PGAA {'PASSES' if pgaa['auroc'].mean() > 0.9 else 'NEEDS WORK'}")
df.to_csv("evidence/noncircular_gene_ranking.csv", index=False)
print("Wrote evidence/noncircular_gene_ranking.csv")
