"""Evaluate headroom-gated decisions from a merged headroom+benchmark table.

Input: CSV with benchmark rows plus a ``headroom_score`` column
       (e.g., from merge_headroom_with_benchmarks.py).

The gate has two modes:
- ``high_predict``: use the prediction model when headroom is high.
- ``high_abstain``: use the reference model when headroom is high (for cases
  where strong distributional signal makes the mean predictor overreach).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def evaluate_headroom_gate(
    metrics: pd.DataFrame,
    *,
    reference_model: str = "no_change",
    prediction_model: str = "context_residual",
    mode: str = "high_abstain",
    threshold: float | str = "calibration",
) -> pd.DataFrame:
    """Add a headroom-gated model row to the benchmark table."""
    if "headroom_score" not in metrics.columns:
        raise ValueError("metrics must contain a 'headroom_score' column")

    ref = metrics[metrics["model"] == reference_model][["unit_id", "rmse"]].rename(
        columns={"rmse": "ref_rmse"}
    )
    pred = metrics[metrics["model"] == prediction_model][["unit_id", "rmse"]].rename(
        columns={"rmse": "pred_rmse"}
    )
    unit_info = ref.merge(pred, on="unit_id", how="inner")

    # Attach headroom_score from any model row for each unit.
    headroom_by_unit = metrics.dropna(subset=["headroom_score"]).drop_duplicates("unit_id")[
        ["unit_id", "headroom_score"]
    ]
    unit_info = unit_info.merge(headroom_by_unit, on="unit_id", how="inner")

    if threshold == "calibration":
        tau = choose_threshold(unit_info, mode=mode)
    else:
        tau = float(threshold)

    if mode == "high_predict":
        use_pred = unit_info["headroom_score"] >= tau
    elif mode == "high_abstain":
        use_pred = unit_info["headroom_score"] < tau
    else:
        raise ValueError(f"mode must be 'high_predict' or 'high_abstain', got {mode}")

    gated_rows: list[dict[str, object]] = []
    for _, row in unit_info.iterrows():
        gated_rows.append(
            {
                "unit_id": row["unit_id"],
                "model": "headroom_gated",
                "rmse": row["pred_rmse"] if use_pred.loc[row.name] else row["ref_rmse"],
                "headroom_score": row["headroom_score"],
                "headroom_threshold": tau,
                "used_prediction": bool(use_pred.loc[row.name]),
            }
        )

    gated = pd.DataFrame(gated_rows)
    ref_meta = metrics[metrics["model"] == reference_model].drop(
        columns=["model", "rmse"], errors="ignore"
    )
    gated = gated.merge(ref_meta, on="unit_id", how="left")

    metrics = metrics[metrics["model"] != "headroom_gated"].copy()
    return pd.concat([metrics, gated], ignore_index=True)


def choose_threshold(unit_info: pd.DataFrame, mode: str, n_grid: int = 20) -> float:
    """Pick threshold by quantile grid to maximize decision utility."""
    scores = unit_info["headroom_score"].dropna().sort_values()
    if scores.empty:
        return 0.0
    if len(scores) == 1:
        return float(scores.iloc[0])
    grid = np.quantile(scores, np.linspace(0, 1, n_grid))
    best_tau, best_utility = grid[0], -np.inf
    for tau in grid:
        utility = decision_utility(unit_info, tau, mode)
        if utility > best_utility:
            best_utility = utility
            best_tau = tau
    return float(best_tau)


def decision_utility(unit_info: pd.DataFrame, tau: float, mode: str) -> float:
    """Sum of (ref_rmse - pred_rmse) over units selected for prediction."""
    if mode == "high_predict":
        selected = unit_info["headroom_score"] >= tau
    else:
        selected = unit_info["headroom_score"] < tau
    if not selected.any():
        return 0.0
    improvement = unit_info.loc[selected, "ref_rmse"] - unit_info.loc[selected, "pred_rmse"]
    return float(improvement.sum())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate headroom-gated decisions")
    parser.add_argument("--merged", type=Path, required=True, help="Merged benchmark+headroom CSV")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--mode", choices=["high_predict", "high_abstain"], default="high_abstain")
    parser.add_argument("--threshold", default="calibration")
    parser.add_argument("--reference-model", default="no_change")
    parser.add_argument("--prediction-model", default="context_residual")
    args = parser.parse_args(argv)

    metrics = pd.read_csv(args.merged)
    gated = evaluate_headroom_gate(
        metrics,
        reference_model=args.reference_model,
        prediction_model=args.prediction_model,
        mode=args.mode,
        threshold=args.threshold,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    gated.to_csv(args.output_dir / "decision_results.csv", index=False)

    summary = (
        gated.groupby("model")
        .agg(
            rmse_mean=("rmse", "mean"),
            rmse_sd=("rmse", "std"),
            n_units=("unit_id", "nunique"),
        )
        .reset_index()
    )
    gated_only = gated[gated["model"] == "headroom_gated"]
    if not gated_only.empty and "used_prediction" in gated_only.columns:
        coverage = float(gated_only["used_prediction"].mean())
        summary.loc[summary["model"] == "headroom_gated", "prediction_coverage"] = coverage

    summary.to_csv(args.output_dir / "decision_summary.csv", index=False)
    threshold_str = (
        gated_only["headroom_threshold"].iloc[0] if not gated_only.empty else "n/a"
    )
    print(f"Mode: {args.mode}, threshold: {threshold_str}")
    print(summary.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
