"""Validation-only conformal intervals and abstention utilities."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class IntervalResult:
    lower: np.ndarray
    upper: np.ndarray
    ood_score: np.ndarray
    nominal_coverage: float


class SplitConformal:
    def __init__(self, coverage: float = 0.9) -> None:
        if not 0 < coverage < 1:
            raise ValueError("coverage must be between zero and one")
        self.coverage = coverage
        self.quantile: float | None = None

    def fit(self, truth: np.ndarray, mean: np.ndarray, scale: np.ndarray) -> "SplitConformal":
        if truth.shape != mean.shape or mean.shape != scale.shape:
            raise ValueError("truth, mean, and scale must have identical shapes")
        safe_scale = np.maximum(scale, 1e-8)
        scores = np.abs(truth - mean) / safe_scale
        level = min(1.0, np.ceil((scores.size + 1) * self.coverage) / scores.size)
        self.quantile = float(np.quantile(scores, level, method="higher"))
        return self

    def predict_interval(self, mean: np.ndarray, scale: np.ndarray) -> IntervalResult:
        if self.quantile is None:
            raise RuntimeError("conformal calibrator must be fit on validation data")
        width = self.quantile * np.maximum(scale, 1e-8)
        return IntervalResult(
            lower=mean - width,
            upper=mean + width,
            ood_score=np.mean(scale, axis=1),
            nominal_coverage=self.coverage,
        )


def interval_metrics(truth: np.ndarray, interval: IntervalResult) -> dict[str, float]:
    coverage = float(np.mean((truth >= interval.lower) & (truth <= interval.upper)))
    return {
        "coverage": coverage,
        "coverage_error": abs(coverage - interval.nominal_coverage),
        "interval_width": float(np.mean(interval.upper - interval.lower)),
    }


def fit_abstention_threshold(validation_ood_score: np.ndarray, retained_fraction: float) -> float:
    if not 0 < retained_fraction <= 1:
        raise ValueError("retained_fraction must be in (0, 1]")
    return float(np.quantile(validation_ood_score, retained_fraction))


def selective_risk(
    unit_losses: np.ndarray, ood_score: np.ndarray, threshold: float
) -> dict[str, float]:
    retained = ood_score <= threshold
    return {
        "coverage": float(retained.mean()),
        "selective_risk": float(unit_losses[retained].mean()) if retained.any() else float("nan"),
    }
