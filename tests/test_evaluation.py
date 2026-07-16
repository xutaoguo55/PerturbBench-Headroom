from pathlib import Path

import numpy as np

from perturbshift_uq.evaluation import (
    DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
    evaluate_predictions,
    macro_summary,
    null_guarded_prediction,
)
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.reporting import RunManifest, write_run_artifacts
from perturbshift_uq.splits import ContextMode, Protocol, build_split


def test_metrics_are_unit_level_and_artifacts_are_machine_readable(tmp_path: Path) -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    table = build_delta_table(dataset, split.test_perturbed_indices, split.test_control_indices)
    metrics = evaluate_predictions(table, np.zeros_like(table.delta))
    assert len(metrics) == len(table.metadata)
    assert {"rmse", "pearson", "spearman", "r2", "top_k_precision"} <= set(metrics)
    assert {"study", "context", "perturbation", "replicate"} <= set(metrics)
    assert np.isfinite(macro_summary(metrics)["rmse"])
    paths = write_run_artifacts(
        tmp_path,
        RunManifest(
            "test", dataset.dataset_id, "1", "synthetic", split.split_id, 0, {}, "UNCOMMITTED"
        ),
        metrics,
    )
    assert all(path.exists() for path in paths)


def test_null_guard_uses_residual_only_with_calibrated_support() -> None:
    calibration_truth = np.array([[1.0, 1.0], [0.0, 0.0]])
    calibration_prediction = np.array([[0.9, 1.1], [1.0, 1.0]])
    calibration_ood = np.array([0.2, 0.8])
    test_prediction = np.array([[2.0, 2.0], [3.0, 3.0]])
    test_ood = np.array([0.1, 0.5])

    guarded = null_guarded_prediction(
        calibration_truth,
        calibration_prediction,
        calibration_ood,
        test_prediction,
        test_ood,
    )

    assert guarded.threshold == 0.2
    np.testing.assert_allclose(guarded.prediction[0], test_prediction[0])
    np.testing.assert_allclose(guarded.prediction[1], np.zeros(2))
    assert guarded.residual_selected_fraction == 0.5


def test_null_guard_falls_back_to_no_change_when_residual_never_wins() -> None:
    guarded = null_guarded_prediction(
        calibration_truth=np.zeros((2, 3)),
        calibration_residual_prediction=np.ones((2, 3)),
        calibration_ood_score=np.array([0.1, 0.2]),
        test_residual_prediction=np.ones((2, 3)),
        test_ood_score=np.array([0.0, 0.1]),
    )

    assert guarded.threshold == float("-inf")
    np.testing.assert_allclose(guarded.prediction, np.zeros((2, 3)))
    assert guarded.residual_selected_fraction == 0.0


def test_null_guard_requires_a_minimum_calibration_win_fraction() -> None:
    guarded = null_guarded_prediction(
        calibration_truth=np.array([[1.0, 1.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]),
        calibration_residual_prediction=np.array(
            [[0.0, 0.0], [1.0, 1.0], [1.0, 1.0], [1.0, 1.0]]
        ),
        calibration_ood_score=np.array([0.1, 0.2, 0.3, 0.4]),
        test_residual_prediction=np.ones((1, 2)),
        test_ood_score=np.array([0.0]),
    )
    assert DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION == 0.25
    assert guarded.threshold == float("-inf")
    np.testing.assert_allclose(guarded.prediction, np.zeros((1, 2)))
