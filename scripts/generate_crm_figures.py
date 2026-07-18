"""Generate CRM-publication-quality figures for PerturbBench-Headroom.

CRM style: clean, minimal, colorblind-friendly, 300dpi TIFF.
Panel layout: 2-column compatible, clear labels, no chartjunk.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

# CRM-compatible styling
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8,
    "axes.titlesize": 9,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
})

# Colorblind-friendly palette (IBM)
CBB_PALETTE = {
    "Norman 2019": "#648FFF",
    "Replogle 2022": "#785EF0",
    "Papalexi 2021": "#DC267F",
    "Schraivogel 2020": "#FE6100",
    "Datlinger 2021": "#FFB000",
    "Datlinger 2017": "#8B8B8B",
    "SciPlex3": "#009E73",
    "Aissa 2021": "#56B4E9",
}

DATASET_ORDER = [
    "NormanWeissman2019_K562_CRISPRa",
    "ReplogleWeissman2022_K562_essential",
    "PapalexiSatija2021_eccite_arrayed_RNA",
    "SchraivogelSteinmetz2020_TAP_SCREEN_chr11",
    "DatlingerBock2021_TCR_CRISPR",
    "DatlingerBock2017_TCR_CRISPR",
]

DATASET_LABELS = {
    "NormanWeissman2019_K562_CRISPRa": "Norman 2019\nK562 CRISPRa",
    "ReplogleWeissman2022_K562_essential": "Replogle 2022\nK562 ess.",
    "PapalexiSatija2021_eccite_arrayed_RNA": "Papalexi 2021\nTHP-1",
    "SchraivogelSteinmetz2020_TAP_SCREEN_chr11": "Schraivogel 2020\nK562 chr11",
    "DatlingerBock2021_TCR_CRISPR": "Datlinger 2021\nJurkat",
    "DatlingerBock2017_TCR_CRISPR": "Datlinger 2017\nJurkat",
}


def load_data():
    hs = pd.read_csv("evidence/combined_headroom_six_datasets_final.tsv", sep="\t")
    # Try to also load drug data if available
    drug_path = Path("evidence/drug_headroom_2000perms.tsv")
    if drug_path.exists():
        drug = pd.read_csv(drug_path, sep="\t")
        hs = pd.concat([hs, drug], ignore_index=True)
    return hs


def fig1_headroom_landscape(hs, outdir):
    """Main figure: headroom distribution across datasets."""
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.2),
                             gridspec_kw={"width_ratios": [1.2, 1]})

    # Panel A: Violin/swarm plot by dataset
    ax = axes[0]
    datasets_present = [d for d in DATASET_ORDER if d in hs["dataset_id"].values]
    positions = range(len(datasets_present))
    colors = [CBB_PALETTE.get(d.split("_")[0], "#888888") for d in datasets_present]

    for i, ds in enumerate(datasets_present):
        vals = hs[hs["dataset_id"] == ds]["headroom_score"].dropna().values
        if len(vals) == 0:
            continue
        # Swarm-like points with jitter
        jitter = np.random.default_rng(42).normal(0, 0.08, len(vals))
        ax.scatter(np.full(len(vals), i) + jitter, vals,
                   c=colors[i], alpha=0.5, s=12, edgecolors="none", rasterized=True)
        # Median marker
        ax.plot([i - 0.25, i + 0.25], [np.median(vals)] * 2,
                color="black", linewidth=1.5)
        # Annotate count
        ax.annotate(f"n={len(vals)}", (i, vals.max() + 0.3),
                    ha="center", fontsize=6, color="gray")

    ax.set_xticks(list(positions))
    ax.set_xticklabels([DATASET_LABELS.get(d, d.split("_")[0]) for d in datasets_present],
                        rotation=25, ha="right", fontsize=6.5)
    ax.set_ylabel("PGAA headroom score")
    ax.set_yscale("log")
    ax.set_ylim(0.3, 20)
    ax.yaxis.set_major_formatter(ticker.ScalarFormatter())
    ax.yaxis.set_minor_formatter(ticker.NullFormatter())
    ax.set_title("A", loc="left", fontweight="bold")

    # Panel B: Headroom vs overreach (reproduction data)
    ax2 = axes[1]
    ae = pd.read_csv("evidence/ahlmann_eltze_reproduction.csv")
    for ds in ae["dataset"].unique():
        sub = ae[ae["dataset"] == ds]
        c = CBB_PALETTE.get("Norman 2019" if "Norman" in ds else "Replogle 2022", "#888888")
        ax2.scatter(sub["headroom"], sub["overreach"],
                    c=c, alpha=0.7, s=25, edgecolors="white", linewidth=0.3,
                    label=ds, rasterized=True)

    ax2.axhline(0, color="black", linestyle="--", linewidth=0.8, alpha=0.5)
    # Annotate strata
    for lo, hi, label, ypos in [(0, 1, "null", -0.01), (1, 2, "near-null", 0.01),
                                  (2, 4, "weak", 0.03), (4, 15, "signal", 0.06)]:
        ax2.axvspan(lo, hi, alpha=0.06, color="gray")
        ax2.text((lo + hi) / 2, ypos, label, ha="center", fontsize=6,
                 color="gray", style="italic")

    ax2.set_xlabel("PGAA headroom score")
    ax2.set_ylabel("Predictor RMSE − no-change RMSE")
    ax2.legend(fontsize=6, loc="upper right", framealpha=0.8)
    ax2.set_title("B", loc="left", fontweight="bold")

    fig.tight_layout()
    fig.savefig(outdir / "Figure1_headroom_landscape.tiff", dpi=300)
    fig.savefig(outdir / "Figure1_headroom_landscape.png", dpi=150)
    plt.close(fig)
    print("Saved Figure 1")


def fig2_constant_predictions(hs, outdir):
    """Show that foundation models produce constant predictions."""
    fm_csv = "evidence/foundation_analysis/all_predictions.csv"
    if not Path(fm_csv).exists():
        print("Foundation model CSV not found, skipping Figure 2")
        return

    fm = pd.read_csv(fm_csv)
    fig, axes = plt.subplots(1, 2, figsize=(7, 3))

    # Panel A: CV% per model per dataset (heatmap-like dot plot)
    ax = axes[0]
    models_show = ["scgpt", "geneformer", "scbert", "uce", "cpa", "gears", "ground_truth"]
    model_labels = ["scGPT", "Gene-\nformer", "scBERT", "UCE", "CPA", "GEARS", "Ground\ntruth"]
    datasets_show = ["adamson", "replogle_k562_essential", "replogle_rpe1_essential"]
    ds_labels = ["Adamson\n2016", "Replogle\nK562", "Replogle\nRPE1"]

    cv_matrix = np.zeros((len(models_show), len(datasets_show)))
    for i, model in enumerate(models_show):
        for j, ds in enumerate(datasets_show):
            sub = fm[(fm["model"] == model) & (fm["dataset"] == ds)]
            if len(sub) >= 5:
                cv_matrix[i, j] = 100 * sub["rmse_no_change"].std() / sub["rmse_no_change"].mean()

    im = ax.imshow(cv_matrix, cmap="YlOrRd", aspect="auto", vmin=0, vmax=5)
    ax.set_xticks(range(len(datasets_show)))
    ax.set_xticklabels(ds_labels, fontsize=7)
    ax.set_yticks(range(len(models_show)))
    ax.set_yticklabels(model_labels, fontsize=7)

    for i in range(len(models_show)):
        for j in range(len(datasets_show)):
            if cv_matrix[i, j] > 0:
                color = "white" if cv_matrix[i, j] > 3 else "black"
                ax.text(j, i, f"{cv_matrix[i, j]:.1f}%", ha="center", va="center",
                        fontsize=7, color=color, fontweight="bold")

    cbar = plt.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("CV (%)", fontsize=7)
    ax.set_title("A  Prediction constancy (CV%)", loc="left", fontweight="bold", fontsize=8)

    # Panel B: scGPT on Norman 2019 headroom-stratified
    ax2 = axes[1]
    norman_csv = "data/ahlmann_eltze/norman_per_pert_rmse.csv"
    if Path(norman_csv).exists():
        ae_n = pd.read_csv(norman_csv)
        hs_map = dict(zip(hs["perturbation"], hs["headroom_score"]))
        ae_n["headroom"] = ae_n["perturbation"].map(hs_map)
        matched = ae_n[ae_n["headroom"].notna()]

        strata_colors = {"Near-null": "#4575B4", "Moderate": "#FDAE61", "Strong": "#D73027"}
        for label, lo, hi in [("Near-null", 1, 4), ("Moderate", 4, 8), ("Strong", 8, 15)]:
            sub = matched[(matched["headroom"] >= lo) & (matched["headroom"] < hi)]
            if len(sub) == 0:
                continue
            ax2.scatter(sub["headroom"], sub["scgpt_rmse"],
                        c=strata_colors[label], label=label, alpha=0.7, s=20,
                        edgecolors="white", linewidth=0.3, rasterized=True)

        # Horizontal line at mean
        ax2.axhline(ae_n["scgpt_rmse"].mean(), color="gray", linestyle="--",
                    linewidth=0.8, alpha=0.5)
        ax2.text(10, ae_n["scgpt_rmse"].mean() + 0.0002, "mean",
                 fontsize=6, color="gray")

    ax2.set_xlabel("PGAA headroom score")
    ax2.set_ylabel("scGPT RMSE (vs zero)")
    ax2.legend(fontsize=6, loc="upper right")
    ax2.set_title("B  Norman 2019: scGPT vs headroom", loc="left", fontweight="bold", fontsize=8)

    fig.tight_layout()
    fig.savefig(outdir / "Figure2_constant_predictions.tiff", dpi=300)
    fig.savefig(outdir / "Figure2_constant_predictions.png", dpi=150)
    plt.close(fig)
    print("Saved Figure 2")


def fig3_gene_ranking(outdir):
    """Gene ranking performance: AUROC bar plot."""
    gr = pd.read_csv("evidence/gene_ranking_results.csv")

    fig, axes = plt.subplots(1, 2, figsize=(7, 3))

    # Panel A: AUROC by method
    ax = axes[0]
    methods = ["PGAA-z", "mean_delta", "ridge"]
    labels = ["PGAA-W\n(z-score)", "|mean delta|\n(baseline)", "Ridge"]
    colors = ["#648FFF", "#DC267F", "#8B8B8B"]

    for i, (method, _label, c) in enumerate(zip(methods, labels, colors)):
        sub = gr[gr["method"] == method]
        mean_val = sub["auroc"].mean()
        std_val = sub["auroc"].std()
        ax.bar(i, mean_val, yerr=std_val, color=c, alpha=0.8, width=0.5,
               capsize=3, error_kw={"linewidth": 0.8})
        ax.text(i, mean_val + 0.01, f"{mean_val:.3f}", ha="center", fontsize=7,
                fontweight="bold")

    ax.set_xticks(range(len(methods)))
    ax.set_xticklabels(labels, fontsize=7)
    ax.set_ylabel("AUROC")
    ax.set_ylim(0.85, 0.96)
    ax.set_title("A  Gene ranking (AUROC)", loc="left", fontweight="bold", fontsize=8)

    # Panel B: Per-target AUROC consistency
    ax2 = axes[1]
    targets = ["CEBPE", "KLF1", "BAK1", "SLC4A1", "DUSP9", "CBL"]
    pgaa = gr[gr["method"] == "PGAA-z"]
    for i, t in enumerate(targets):
        sub = pgaa[pgaa["held_out"] == t]
        mean_val = sub["auroc"].mean()
        std_val = sub["auroc"].std()
        ax2.bar(i, mean_val, yerr=std_val, color="#648FFF", alpha=0.7, width=0.5,
                capsize=3, error_kw={"linewidth": 0.8})
        ax2.text(i, mean_val + 0.005, f"{mean_val:.3f}", ha="center", fontsize=6)

    ax2.axhline(0.888, color="#DC267F", linestyle="--", linewidth=0.8, alpha=0.5,
                label="baseline (0.888)")
    ax2.axhline(0.5, color="gray", linestyle=":", linewidth=0.5, alpha=0.5,
                label="random (0.5)")
    ax2.set_xticks(range(len(targets)))
    ax2.set_xticklabels(targets, fontsize=7)
    ax2.set_ylabel("AUROC")
    ax2.set_ylim(0.4, 1.0)
    ax2.legend(fontsize=6, loc="lower right")
    ax2.set_title("B  Per-target PGAA-W AUROC", loc="left", fontweight="bold", fontsize=8)

    fig.tight_layout()
    fig.savefig(outdir / "Figure3_gene_ranking.tiff", dpi=300)
    fig.savefig(outdir / "Figure3_gene_ranking.png", dpi=150)
    plt.close(fig)
    print("Saved Figure 3")


def fig4_calibration_diagnostic(hs, outdir):
    """Calibration: pi0-hat + S1 vs S2 contributions."""
    fig, axes = plt.subplots(1, 2, figsize=(7, 3))

    # Panel A: pi0-hat for all perturbations
    ax = axes[0]
    pi0_vals = hs["pi0_s1"].dropna()
    ax.bar(0, (pi0_vals == 1.0).sum(), color="#648FFF", alpha=0.8, label="pi0-hat = 1.0")
    ax.bar(1, (pi0_vals < 1.0).sum(), color="#DC267F", alpha=0.8, label="pi0-hat < 1.0")
    ax.bar(2, pi0_vals.isna().sum(), color="#8B8B8B", alpha=0.8, label="not computed")
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["pi0-hat = 1.0", "pi0-hat < 1.0", "N/A"], fontsize=7)
    ax.set_ylabel("Number of perturbations")
    ax.legend(fontsize=6)
    ax.set_title("A  PGAA-W calibration (pi0-hat)", loc="left", fontweight="bold", fontsize=8)

    # Annotate
    ax.text(0, (pi0_vals == 1.0).sum() + 0.5,
            f"{(pi0_vals == 1.0).sum()}", ha="center", fontsize=7, fontweight="bold")

    # Panel B: S1 vs S2 per perturbation
    ax2 = axes[1]
    datasets_present = [d for d in DATASET_ORDER if d in hs["dataset_id"].values]
    for ds in datasets_present:
        sub = hs[hs["dataset_id"] == ds]
        c = CBB_PALETTE.get(ds.split("_")[0], "#888888")
        label = DATASET_LABELS.get(ds, ds).split("\n")[0]
        ax2.scatter(sub["top_k_mean_s1"], sub["top_k_mean_s2"],
                    c=c, alpha=0.6, s=15, edgecolors="none", label=label, rasterized=True)

    # Annotate CEBPE
    cebpe = hs[hs["perturbation"] == "CEBPE"]
    if len(cebpe) > 0:
        ax2.annotate("CEBPE",
                     (cebpe["top_k_mean_s1"].values[0], cebpe["top_k_mean_s2"].values[0]),
                     xytext=(5, 5), textcoords="offset points", fontsize=7,
                     fontweight="bold", color="#D73027",
                     arrowprops=dict(arrowstyle="->", color="#D73027", lw=0.8))

    ax2.set_xlabel("PGAA-W (top-50 mean W_std)")
    ax2.set_ylabel("PGAA-H (top-50 mean S2)")
    ax2.legend(fontsize=5.5, loc="upper left", ncol=2)
    ax2.set_title("B  S1 vs S2 signal composition", loc="left", fontweight="bold", fontsize=8)

    fig.tight_layout()
    fig.savefig(outdir / "Figure4_calibration.tiff", dpi=300)
    fig.savefig(outdir / "Figure4_calibration.png", dpi=150)
    plt.close(fig)
    print("Saved Figure 4")


def main():
    outdir = Path("figures_headroom_v2")
    outdir.mkdir(exist_ok=True)

    print("Loading data...")
    hs = load_data()
    print(f"  {len(hs)} perturbations, {hs['dataset_id'].nunique()} datasets")

    fig1_headroom_landscape(hs, outdir)
    fig2_constant_predictions(hs, outdir)
    fig3_gene_ranking(outdir)
    fig4_calibration_diagnostic(hs, outdir)

    print(f"\nAll figures saved to {outdir}/")


if __name__ == "__main__":
    main()
