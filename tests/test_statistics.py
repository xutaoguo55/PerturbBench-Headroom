import numpy as np
import pandas as pd

from perturbshift_uq.statistics import (
    dataset_selection_sensitivity,
    failure_cases,
    hierarchical_paired_summary,
    paired_bootstrap,
    risk_coverage_curve,
)


def test_paired_bootstrap_requires_shared_frozen_units() -> None:
    model = pd.DataFrame({"unit_id": ["a", "b", "c"], "rmse": [1.0, 2.0, 3.0]})
    reference = pd.DataFrame({"unit_id": ["a", "b", "c"], "rmse": [2.0, 3.0, 4.0]})
    result = paired_bootstrap(model, reference, "rmse", "model", "reference", n_resamples=100)
    assert result.n_units == 3
    assert result.point_difference == -1.0


def test_failure_and_risk_coverage_keep_all_units_visible() -> None:
    metrics = pd.DataFrame({"unit_id": ["a", "b", "c"], "rmse": [1.0, 3.0, 2.0]})
    assert failure_cases(metrics, 2)["unit_id"].tolist() == ["b", "c"]
    curve = risk_coverage_curve(metrics["rmse"].to_numpy(), np.array([0.1, 0.3, 0.2]))
    assert curve["coverage"].iloc[-1] == 1.0


def test_hierarchical_summary_collapses_seeds_before_pairing() -> None:
    metrics = pd.DataFrame(
        {
            "dataset_id": ["d1"] * 8,
            "unit_id": ["u1", "u1", "u2", "u2"] * 2,
            "model": ["no_change"] * 4 + ["context_residual"] * 4,
            "rmse": [1.0, 1.2, 2.0, 2.2, 1.5, 1.7, 2.5, 2.7],
        }
    )
    summary, comparisons = hierarchical_paired_summary(metrics, n_resamples=100, seed=3)
    residual = summary[summary["model"] == "context_residual"].iloc[0]
    assert residual["n_units"] == 2
    assert comparisons.loc[0, "point_difference_rmse"] == 0.5
    assert comparisons.loc[0, "n_units"] == 2


def test_dataset_selection_sensitivity_uses_fixed_leave_one_out_subsets() -> None:
    metrics = pd.DataFrame(
        {
            "dataset_id": ["d1", "d1", "d2", "d2"] * 2,
            "unit_id": ["u1", "u2", "u1", "u2"] * 2,
            "model": ["no_change"] * 4 + ["context_residual"] * 4,
            "rmse": [1.0, 1.2, 2.0, 2.2, 1.5, 1.7, 2.5, 2.7],
        }
    )
    result = dataset_selection_sensitivity(metrics)
    assert set(result["subset_id"]) == {"all", "leave_one_out::d1", "leave_one_out::d2"}
    all_residual = result.query("subset_id == 'all' and model == 'context_residual'").iloc[0]
    assert all_residual["dataset_macro_rmse"] == 2.1
    assert all_residual["paired_rmse_difference_vs_reference"] == 0.5
