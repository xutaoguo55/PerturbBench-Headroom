"""Frozen-prediction evaluation with unit-level macro summaries."""

from __future__ import annotations

import warnings
from dataclasses import asdict, dataclass
from typing import Any, Callable

import numpy as np
import pandas as pd
from scipy.stats import ConstantInputWarning, pearsonr, spearmanr
from sklearn.metrics import r2_score

from perturbshift_uq.pseudobulk import DeltaTable

DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN = 0.05
DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION = 0.25


@dataclass(frozen=True)
class MetricRow:
    unit_id: str
    study: str
    context: str
    perturbation: str
    replicate: str
    rmse: float
    pearson: float
    spearman: float
    r2: float
    direction_accuracy: float
    top_k_precision: float
    top_k_recall: float


@dataclass(frozen=True)
class NullGuardResult:
    prediction: np.ndarray
    threshold: float
    residual_selected_fraction: float


def _safe_correlation(
    function: Callable[[np.ndarray, np.ndarray], Any], truth: np.ndarray, prediction: np.ndarray
) -> float:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConstantInputWarning)
        value = function(truth, prediction).statistic
    return float(value) if np.isfinite(value) else float("nan")


def evaluate_predictions(table: DeltaTable, prediction: np.ndarray, top_k: int = 3) -> pd.DataFrame:
    """Evaluate one row per perturbation-context unit; never pool cells for a headline metric."""
    table.validate()
    if prediction.shape != table.delta.shape:
        raise ValueError("prediction and truth must have identical shapes")
    rows: list[MetricRow] = []
    for index, (truth, predicted) in enumerate(zip(table.delta, prediction)):
        truth_top = set(np.argsort(np.abs(truth))[-top_k:])
        predicted_top = set(np.argsort(np.abs(predicted))[-top_k:])
        overlap = len(truth_top & predicted_top)
        metadata = table.metadata.iloc[index]
        rows.append(
            MetricRow(
                unit_id=f"{metadata['study']}|{metadata['context']}|{metadata['perturbation']}|{metadata['replicate']}",
                study=str(metadata["study"]),
                context=str(metadata["context"]),
                perturbation=str(metadata["perturbation"]),
                replicate=str(metadata["replicate"]),
                rmse=float(np.sqrt(np.mean((truth - predicted) ** 2))),
                pearson=_safe_correlation(pearsonr, truth, predicted),
                spearman=_safe_correlation(spearmanr, truth, predicted),
                r2=float(r2_score(truth, predicted)),
                direction_accuracy=float(np.mean(np.sign(truth) == np.sign(predicted))),
                top_k_precision=overlap / top_k,
                top_k_recall=overlap / top_k,
            )
        )
    return pd.DataFrame([asdict(row) for row in rows])


def null_guarded_prediction(
    calibration_truth: np.ndarray,
    calibration_residual_prediction: np.ndarray,
    calibration_ood_score: np.ndarray,
    test_residual_prediction: np.ndarray,
    test_ood_score: np.ndarray,
    null_prediction: np.ndarray | None = None,
    minimum_relative_gain: float = DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
    minimum_calibration_win_fraction: float = DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
) -> NullGuardResult:
    """Use residual predictions only where calibration beats a null no-change rule."""
    if not 0 <= minimum_relative_gain < 1:
        raise ValueError("minimum_relative_gain must be in [0, 1)")
    if not 0 <= minimum_calibration_win_fraction <= 1:
        raise ValueError("minimum_calibration_win_fraction must be in [0, 1]")
    if calibration_truth.shape != calibration_residual_prediction.shape:
        raise ValueError("calibration truth and residual prediction must match")
    if calibration_truth.shape[0] != calibration_ood_score.shape[0]:
        raise ValueError("calibration ood score must be one value per calibration unit")
    if test_residual_prediction.shape[0] != test_ood_score.shape[0]:
        raise ValueError("test ood score must be one value per test unit")
    if null_prediction is None:
        null_prediction = np.zeros_like(test_residual_prediction)
    if null_prediction.shape != test_residual_prediction.shape:
        raise ValueError("null prediction and residual prediction must match")

    calibration_null = np.zeros_like(calibration_truth)
    residual_rmse = np.sqrt(
        np.mean((calibration_truth - calibration_residual_prediction) ** 2, axis=1)
    )
    null_rmse = np.sqrt(np.mean((calibration_truth - calibration_null) ** 2, axis=1))
    residual_wins = residual_rmse < null_rmse * (1.0 - minimum_relative_gain)
    threshold = (
        float(np.max(calibration_ood_score[residual_wins]))
        if residual_wins.mean() >= minimum_calibration_win_fraction
        else float("-inf")
    )
    use_residual = test_ood_score <= threshold
    guarded = null_prediction.copy()
    guarded[use_residual] = test_residual_prediction[use_residual]
    return NullGuardResult(
        prediction=guarded,
        threshold=threshold,
        residual_selected_fraction=float(use_residual.mean()),
    )


def macro_summary(metrics: pd.DataFrame) -> pd.Series:
    numeric = metrics.drop(columns=["unit_id", "model"], errors="ignore")
    return numeric.mean(axis=0, skipna=True, numeric_only=True)
