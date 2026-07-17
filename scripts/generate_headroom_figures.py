"""Generate publication-quality figures for the headroom manuscript."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path


def load_data():
    headroom = pd.read_csv("evidence/combined_headroom_six_datasets_final.tsv", sep="\t")
    # merged benchmark data no longer kept in /tmp; skip Fig 1/3 if unavailable
    merged = None
    merged_path = Path("/tmp/merged_all_benchmarks.csv")
    if merged_path.exists():
        merged = pd.read_csv(merged_path)
    return headroom, merged


def _dataset_label(ds: str) -> str:
    mapping = {
        "NormanWeissman2019_K562_CRISPRa": "Norman 2019",
        "PapalexiSatija2021_eccite_arrayed_RNA": "Papalexi 2021",
        "SchraivogelSteinmetz2020_TAP_SCREEN_chr11": "Schraivogel 2020",
        "DatlingerBock2017_TCR_CRISPR": "Datlinger 2017",
        "DatlingerBock2021_TCR_CRISPR": "Datlinger 2021",
        "ReplogleWeissman2022_K562_essential": "Replogle 2022",
    }
    return mapping.get(ds, ds)


def fig1_headroom_vs_overreach(headroom, merged, outdir: Path):
    """Scatter: headroom score vs (context_residual RMSE - no_change RMSE)."""
    subset = merged[merged["model"].isin(["no_change", "context_residual"])]
    subset = subset[subset["headroom_score"].notna()]
    pivot = (
        subset.pivot_table(
            index=["unit_id", "headroom_score", "matched_perturbation"],
            columns="model",
            values="rmse",
        )
        .reset_index()
        .dropna()
    )
    pivot["overreach"] = pivot["context_residual"] - pivot["no_change"]

    # Map dataset
    ds_map = {}
    for _, row in headroom.iterrows():
        ds_map[row["perturbation"]] = row["dataset_id"]
    pivot["dataset_id"] = pivot["matched_perturbation"].map(ds_map).fillna("other")

    fig, ax = plt.subplots(figsize=(5, 4))
    colors = {"NormanWeissman2019_K562_CRISPRa": "#d62728",
              "PapalexiSatija2021_eccite_arrayed_RNA": "#1f77b4",
              "SchraivogelSteinmetz2020_TAP_SCREEN_chr11": "#2ca02c",
              "DatlingerBock2017_TCR_CRISPR": "#ff7f0e",
              "DatlingerBock2021_TCR_CRISPR": "#9467bd"}
    for ds in pivot["dataset_id"].unique():
        sub = pivot[pivot["dataset_id"] == ds]
        ax.scatter(sub["headroom_score"], sub["overreach"],
                   c=colors.get(ds, "#888888"), label=_dataset_label(ds),
                   alpha=0.6, s=15, edgecolors="none")
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
    ax.set_xlabel("PGAA headroom score")
    ax.set_ylabel("residual RMSE - no-change RMSE\n(positive = overreach)")
    ax.legend(fontsize=7, loc="upper left")
    ax.set_title("Distribution-aware headroom vs prediction overreach")
    fig.tight_layout()
    fig.savefig(outdir / "figure1_headroom_vs_overreach.tiff", dpi=300, bbox_inches="tight")
    fig.savefig(outdir / "figure1_headroom_vs_overreach.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved Fig 1 to {outdir}")


def fig2_headroom_distribution(headroom, outdir: Path):
    """Boxplot of headroom scores by dataset."""
    fig, ax = plt.subplots(figsize=(6, 3.5))
    datasets = ["NormanWeissman2019_K562_CRISPRa",
                "ReplogleWeissman2022_K562_essential",
                "PapalexiSatija2021_eccite_arrayed_RNA",
                "SchraivogelSteinmetz2020_TAP_SCREEN_chr11",
                "DatlingerBock2021_TCR_CRISPR",
                "DatlingerBock2017_TCR_CRISPR"]
    data = [headroom[headroom["dataset_id"] == ds]["headroom_score"].dropna().values
            for ds in datasets]
    labels = [_dataset_label(ds) for ds in datasets]
    bp = ax.boxplot(data, labels=labels, patch_artist=True, showfliers=True)
    colors = ["#d62728", "#ff7f0e", "#1f77b4", "#2ca02c", "#9467bd", "#8c564b"]
    for patch, c in zip(bp["boxes"], colors):
        patch.set_facecolor(c)
        patch.set_alpha(0.6)
    ax.set_ylabel("PGAA headroom score")
    ax.set_title("Headroom distribution by dataset")
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(outdir / "figure2_headroom_distribution.tiff", dpi=300, bbox_inches="tight")
    fig.savefig(outdir / "figure2_headroom_distribution.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved Fig 2 to {outdir}")


def fig3_decision_utility(merged, outdir: Path):
    """Bar plot of decision utility: RMSE by model."""
    subset = merged[merged["headroom_score"].notna()].copy()
    if "model" not in subset.columns:
        print("Warning: no model column in merged data, skipping Fig 3")
        return
    summary = (
        subset.groupby("model")
        .agg(rmse_mean=("rmse", "mean"), n_units=("unit_id", "nunique"))
        .reset_index()
        .sort_values("rmse_mean")
    )

    fig, ax = plt.subplots(figsize=(5, 3.5))
    bars = ax.bar(range(len(summary)), summary["rmse_mean"],
                  color=[("#2ca02c" if m == "no_change" else
                          "#d62728" if m == "context_residual" else
                          "#1f77b4" if "headroom" in str(m) else "#888888")
                         for m in summary["model"]])
    ax.set_xticks(range(len(summary)))
    ax.set_xticklabels(summary["model"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Mean RMSE")
    ax.set_title("Decision utility by model\n(lower = better)")
    fig.tight_layout()
    fig.savefig(outdir / "figure3_decision_utility.tiff", dpi=300, bbox_inches="tight")
    fig.savefig(outdir / "figure3_decision_utility.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved Fig 3 to {outdir}")


def fig4_calibration(headroom, outdir: Path):
    """pi0-hat calibration diagnostic for Norman 2019."""
    norman = headroom[headroom["dataset_id"] == "NormanWeissman2019_K562_CRISPRa"].copy()
    if norman.empty or "pi0_s1" not in norman.columns:
        print("Warning: no calibration data, skipping Fig 4")
        return
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3))
    # Left: pi0 per target
    norman_sorted = norman.sort_values("headroom_score")
    colors = ["#d62728" if h > 5 else "#2ca02c" if h > 2 else "#888888"
              for h in norman_sorted["headroom_score"]]
    ax1.barh(range(len(norman_sorted)), norman_sorted["headroom_score"], color=colors)
    ax1.set_yticks(range(len(norman_sorted)))
    ax1.set_yticklabels(norman_sorted["perturbation"], fontsize=8)
    ax1.set_xlabel("Headroom score")
    ax1.set_title("Norman 2019 per-perturbation headroom")
    # Right: S1 vs S2 contributions
    ax2.scatter(norman["top_k_mean_s1"], norman["top_k_mean_s2"],
                c=norman["headroom_score"], cmap="RdYlGn", s=60, edgecolors="k", linewidth=0.5)
    for _, row in norman.iterrows():
        ax2.annotate(row["perturbation"], (row["top_k_mean_s1"], row["top_k_mean_s2"]),
                     fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax2.set_xlabel("PGAA-W top-50 mean (W_std)")
    ax2.set_ylabel("PGAA-H top-50 mean (S2)")
    ax2.set_title("S1 vs S2 contributions")
    fig.tight_layout()
    fig.savefig(outdir / "figure4_calibration.tiff", dpi=300, bbox_inches="tight")
    fig.savefig(outdir / "figure4_calibration.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved Fig 4 to {outdir}")


def main():
    outdir = Path("figures_headroom")
    outdir.mkdir(exist_ok=True)
    print("Loading data...")
    headroom, merged = load_data()
    print(f"  headroom: {len(headroom)} perturbations")
    if merged is not None:
        print(f"  merged: {len(merged)} rows")
        fig1_headroom_vs_overreach(headroom, merged, outdir)
        fig3_decision_utility(merged, outdir)
    else:
        print("  merged benchmark data not available, skipping Fig 1 and Fig 3")
    fig2_headroom_distribution(headroom, outdir)
    fig4_calibration(headroom, outdir)
    print(f"\nAll figures saved to {outdir}/")


if __name__ == "__main__":
    main()
