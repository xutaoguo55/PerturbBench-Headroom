"""Unit-level paired inference for frozen model comparisons."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BootstrapComparison:
    metric: str
    model: str
    reference: str
    point_difference: float
    ci_lower: float
    ci_upper: float
    n_units: int


def paired_bootstrap(
    model_metrics: pd.DataFrame,
    reference_metrics: pd.DataFrame,
    metric: str,
    model: str,
    reference: str,
    n_resamples: int = 1_000,
    seed: int = 0,
) -> BootstrapComparison:
    """Bootstrap paired unit differences; callers must provide the same frozen units."""
    left = model_metrics[["unit_id", metric]].rename(columns={metric: "model_value"})
    right = reference_metrics[["unit_id", metric]].rename(columns={metric: "reference_value"})
    paired = left.merge(right, on="unit_id", how="inner", validate="one_to_one").dropna()
    if len(paired) < 2:
        raise ValueError("paired bootstrap requires at least two non-missing shared units")
    differences = (paired["model_value"] - paired["reference_value"]).to_numpy()
    rng = np.random.default_rng(seed)
    samples = np.array(
        [
            rng.choice(differences, size=len(differences), replace=True).mean()
            for _ in range(n_resamples)
        ]
    )
    return BootstrapComparison(
        metric=metric,
        model=model,
        reference=reference,
        point_difference=float(differences.mean()),
        ci_lower=float(np.quantile(samples, 0.025)),
        ci_upper=float(np.quantile(samples, 0.975)),
        n_units=len(differences),
    )


def failure_cases(metrics: pd.DataFrame, count: int = 10) -> pd.DataFrame:
    """Return worst frozen units without filtering them out of the benchmark."""
    if "rmse" not in metrics or "unit_id" not in metrics:
        raise ValueError("metrics must include unit_id and rmse")
    return (
        metrics.sort_values("rmse", ascending=False, kind="stable")
        .head(count)
        .reset_index(drop=True)
    )


def risk_coverage_curve(unit_losses: np.ndarray, ood_score: np.ndarray) -> pd.DataFrame:
    """Compute selective risk at all observed score cutoffs without tuning on test data."""
    if len(unit_losses) != len(ood_score):
        raise ValueError("losses and OOD scores must have equal length")
    rows: list[dict[str, float]] = []
    for threshold in np.unique(np.sort(ood_score)):
        keep = ood_score <= threshold
        rows.append(
            {
                "threshold": float(threshold),
                "coverage": float(keep.mean()),
                "selective_risk": float(unit_losses[keep].mean()),
            }
        )
    return pd.DataFrame(rows)
