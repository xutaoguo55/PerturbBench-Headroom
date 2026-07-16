import numpy as np
import pandas as pd

from perturbshift_uq.statistics import failure_cases, paired_bootstrap, risk_coverage_curve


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
