"""Threshold sweep for headroom-gated abstention.

Shows how RMSE and prediction coverage change as the abstention threshold varies.
Useful for deciding whether headroom-aware selective prediction has value.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def main() -> None:
    merged = pd.read_csv("/tmp/merged_headroom_benchmarks.csv")
    merged = merged[merged["model"].isin(["no_change", "context_residual"])]

    # One row per unit with headroom, no_change RMSE, and context_residual RMSE.
    unit_info = (
        merged.pivot_table(
            index=["unit_id", "headroom_score", "held_out_perturbation"],
            columns="model",
            values="rmse",
        )
        .reset_index()
        .dropna()
    )

    thresholds = np.quantile(unit_info["headroom_score"], np.linspace(0, 1, 11))
    rows: list[dict[str, float]] = []
    for tau in thresholds:
        use_pred = unit_info["headroom_score"] < tau  # high-abstain: predict only when headroom low
        rmse = np.where(use_pred, unit_info["context_residual"], unit_info["no_change"]).mean()
        rows.append(
            {
                "threshold": tau,
                "coverage": float(use_pred.mean()),
                "rmse": float(rmse),
                "n_predict": int(use_pred.sum()),
                "n_abstain": int((~use_pred).sum()),
            }
        )

    df = pd.DataFrame(rows)
    print(df.to_string(index=False))

    # Best fixed threshold by RMSE.
    best = df.loc[df["rmse"].idxmin()]
    print(
        f"\nBest fixed threshold: {best['threshold']:.4f}, "
        f"RMSE={best['rmse']:.4f}, coverage={best['coverage']:.2f}"
    )
    print(f"no_change RMSE: {unit_info['no_change'].mean():.4f}")
    print(f"context_residual RMSE: {unit_info['context_residual'].mean():.4f}")


if __name__ == "__main__":
    main()
