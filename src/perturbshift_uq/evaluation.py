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


@dataclass(frozen=True)
class MetricRow:
    unit_id: str
    rmse: float
    pearson: float
    spearman: float
    r2: float
    direction_accuracy: float
    top_k_precision: float
    top_k_recall: float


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


def macro_summary(metrics: pd.DataFrame) -> pd.Series:
    numeric = metrics.drop(columns=["unit_id", "model"], errors="ignore")
    return numeric.mean(axis=0, skipna=True, numeric_only=True)
