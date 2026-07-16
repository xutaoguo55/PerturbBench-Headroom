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


def hierarchical_paired_summary(
    metrics: pd.DataFrame,
    reference: str = "no_change",
    n_resamples: int = 2_000,
    seed: int = 0,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summarize frozen unit losses by dataset and paired bootstrap versus a reference.

    Replicate rows with the same dataset/unit/model (for example, random seeds) are
    averaged before inference. This prevents a dataset with more seeds or cells from
    silently receiving greater weight. The returned tables are suitable for audit
    reports; a dataset with fewer than two paired units receives missing CI fields.
    """
    required = {"dataset_id", "unit_id", "model", "rmse"}
    if not required.issubset(metrics.columns):
        missing = sorted(required - set(metrics.columns))
        raise ValueError(f"metrics missing required columns: {missing}")
    if n_resamples <= 0:
        raise ValueError("n_resamples must be positive")
    collapsed = (
        metrics[["dataset_id", "unit_id", "model", "rmse"]]
        .dropna(subset=["rmse"])
        .groupby(["dataset_id", "unit_id", "model"], sort=True, as_index=False)["rmse"]
        .mean()
    )
    if reference not in set(collapsed["model"]):
        raise ValueError(f"reference model is absent: {reference}")

    summary_rows: list[dict[str, object]] = []
    comparison_rows: list[dict[str, object]] = []
    rng = np.random.default_rng(seed)
    datasets = sorted(collapsed["dataset_id"].astype(str).unique())
    models = sorted(set(collapsed["model"].astype(str)) - {reference})
    for dataset_id in datasets:
        subset = collapsed[collapsed["dataset_id"].astype(str) == dataset_id]
        for model in [reference, *models]:
            values = subset.loc[subset["model"].astype(str) == model, "rmse"]
            summary_rows.append(
                {
                    "dataset_id": dataset_id,
                    "model": model,
                    "rmse_mean": float(values.mean()) if len(values) else np.nan,
                    "rmse_sd": float(values.std(ddof=1)) if len(values) > 1 else np.nan,
                    "n_units": int(len(values)),
                }
            )
        ref = subset[subset["model"].astype(str) == reference][["unit_id", "rmse"]].rename(
            columns={"rmse": "reference_rmse"}
        )
        for model in models:
            left = subset[subset["model"].astype(str) == model][["unit_id", "rmse"]].rename(
                columns={"rmse": "model_rmse"}
            )
            paired = left.merge(ref, on="unit_id", how="inner", validate="one_to_one").dropna()
            differences = (paired["model_rmse"] - paired["reference_rmse"]).to_numpy()
            n_units = len(differences)
            if n_units >= 2:
                samples = np.asarray(
                    [
                        rng.choice(differences, size=n_units, replace=True).mean()
                        for _ in range(n_resamples)
                    ]
                )
                lower, upper = np.quantile(samples, [0.025, 0.975])
                point = float(differences.mean())
            else:
                point, lower, upper = np.nan, np.nan, np.nan
            comparison_rows.append(
                {
                    "dataset_id": dataset_id,
                    "model": model,
                    "reference": reference,
                    "point_difference_rmse": point,
                    "ci_lower": float(lower),
                    "ci_upper": float(upper),
                    "n_units": n_units,
                }
            )
    summary = pd.DataFrame(summary_rows)
    comparisons = pd.DataFrame(comparison_rows)
    overall = (
        summary.dropna(subset=["rmse_mean"])
        .groupby("model", sort=True)["rmse_mean"]
        .agg(["mean", "std", "count"])
        .reset_index()
        .rename(
            columns={
                "mean": "dataset_macro_rmse",
                "std": "dataset_macro_sd",
                "count": "n_datasets",
            }
        )
    )
    summary = summary.merge(overall, on="model", how="left")
    return summary, comparisons


def dataset_selection_sensitivity(
    metrics: pd.DataFrame,
    reference: str = "no_change",
) -> pd.DataFrame:
    """Report fixed full and leave-one-dataset-out macro summaries.

    The subsets are determined only by the registered dataset identifiers, never by
    observed performance. Random-seed rows are collapsed within dataset/unit/model
    before dataset means are calculated, so the output is a sensitivity diagnostic
    rather than a model-selection procedure.
    """
    required = {"dataset_id", "unit_id", "model", "rmse"}
    if not required.issubset(metrics.columns):
        missing = sorted(required - set(metrics.columns))
        raise ValueError(f"metrics missing required columns: {missing}")
    collapsed = (
        metrics[["dataset_id", "unit_id", "model", "rmse"]]
        .dropna(subset=["rmse"])
        .groupby(["dataset_id", "unit_id", "model"], sort=True, as_index=False)["rmse"]
        .mean()
    )
    datasets = sorted(collapsed["dataset_id"].astype(str).unique())
    if len(datasets) < 2:
        raise ValueError("dataset selection sensitivity requires at least two datasets")
    if reference not in set(collapsed["model"].astype(str)):
        raise ValueError(f"reference model is absent: {reference}")
    dataset_means = (
        collapsed.assign(dataset_id=collapsed["dataset_id"].astype(str))
        .groupby(["dataset_id", "model"], sort=True, as_index=False)["rmse"]
        .mean()
    )
    subsets = [("all", None, datasets)] + [
        (
            f"leave_one_out::{dataset_id}",
            dataset_id,
            [item for item in datasets if item != dataset_id],
        )
        for dataset_id in datasets
    ]
    models = sorted(dataset_means["model"].astype(str).unique())
    rows: list[dict[str, object]] = []
    for subset_id, excluded_dataset, included in subsets:
        subset = dataset_means[dataset_means["dataset_id"].isin(included)]
        for model in models:
            values = subset.loc[subset["model"] == model, "rmse"]
            paired = subset.loc[
                subset["model"].isin([model, reference]),
                ["dataset_id", "model", "rmse"],
            ]
            paired = paired.pivot(index="dataset_id", columns="model", values="rmse").dropna()
            difference = (
                float((paired[model] - paired[reference]).mean())
                if model != reference and len(paired)
                else 0.0 if model == reference else np.nan
            )
            rows.append(
                {
                    "subset_id": subset_id,
                    "excluded_dataset": excluded_dataset,
                    "included_datasets": ";".join(included),
                    "n_datasets": len(included),
                    "model": model,
                    "reference": reference,
                    "dataset_macro_rmse": float(values.mean()) if len(values) else np.nan,
                    "dataset_macro_sd": float(values.std(ddof=1)) if len(values) > 1 else np.nan,
                    "paired_rmse_difference_vs_reference": difference,
                    "n_paired_datasets": int(len(paired)) if model != reference else len(included),
                }
            )
    return pd.DataFrame(rows)
