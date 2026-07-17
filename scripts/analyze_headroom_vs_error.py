"""Quick exploratory analysis: PGAA headroom vs prediction error.

Input: merged_headroom_benchmarks.csv (e.g., from merge_headroom_all_benchmarks.py)
Output: printed correlation and a scatter plot.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import scipy.stats as stats


def analyze(merged_path: Path, output_plot: Path) -> None:
    merged = pd.read_csv(merged_path)
    # Focus on context_residual and no_change models.
    subset = merged[merged["model"].isin(["no_change", "context_residual"])]
    subset = subset[subset["headroom_score"].notna()]

    # Compute unit-level RMSE difference: context_residual - no_change.
    pivot = (
        subset.pivot_table(
            index=["unit_id", "headroom_score", "matched_perturbation"],
            columns="model",
            values="rmse",
        )
        .reset_index()
        .dropna()
    )
    pivot["rmse_difference"] = pivot["context_residual"] - pivot["no_change"]

    print(f"Units with headroom: {len(pivot)}")
    corr, pval = stats.pearsonr(pivot["headroom_score"], pivot["rmse_difference"])
    print(f"Pearson r (headroom vs residual - no_change RMSE): {corr:.4f}, p={pval:.4g}")

    # Group by perturbation.
    grouped = (
        pivot.groupby("matched_perturbation")
        .agg(
            headroom_score=("headroom_score", "mean"),
            rmse_difference=("rmse_difference", "mean"),
            n_units=("unit_id", "count"),
        )
        .reset_index()
    )
    print("\nTop 10 perturbations by overreach:")
    print(grouped.sort_values("rmse_difference", ascending=False).head(10).to_string(index=False))

    if len(grouped) >= 3:
        corr_g, pval_g = stats.pearsonr(grouped["headroom_score"], grouped["rmse_difference"])
        print(f"\nGrouped Pearson r: {corr_g:.4f}, p={pval_g:.4g}")

    # Scatter plot.
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(pivot["headroom_score"], pivot["rmse_difference"], alpha=0.2, s=10)
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
    ax.set_xlabel("PGAA headroom score")
    ax.set_ylabel("context_residual RMSE - no_change RMSE")
    ax.set_title("Headroom vs prediction overreach")
    fig.tight_layout()
    fig.savefig(output_plot, dpi=300, bbox_inches="tight")
    print(f"\nSaved plot to {output_plot}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--merged", type=Path, default=Path("/tmp/merged_all_benchmarks.csv"))
    parser.add_argument("--output-plot", type=Path, default=Path("/tmp/headroom_vs_overreach.png"))
    args = parser.parse_args()
    analyze(args.merged, args.output_plot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
