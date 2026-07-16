import numpy as np

from perturbshift_uq.uncertainty import (
    SplitConformal,
    fit_abstention_threshold,
    interval_metrics,
    selective_risk,
)


def test_conformal_intervals_and_validation_only_abstention() -> None:
    truth = np.array([[1.0, -1.0], [2.0, -2.0]])
    mean = np.zeros_like(truth)
    scale = np.ones_like(truth)
    calibrator = SplitConformal(coverage=0.9).fit(truth, mean, scale)
    interval = calibrator.predict_interval(mean, scale)
    metrics = interval_metrics(truth, interval)
    assert 0 <= metrics["coverage"] <= 1
    threshold = fit_abstention_threshold(interval.ood_score, retained_fraction=0.5)
    result = selective_risk(np.array([1.0, 2.0]), interval.ood_score, threshold)
    assert 0 < result["coverage"] <= 1
