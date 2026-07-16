"""Comparable strong simple baselines over the shared DeltaTable contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.preprocessing import OneHotEncoder

from perturbshift_uq.pseudobulk import DeltaTable


class Baseline(ABC):
    @abstractmethod
    def fit(self, table: DeltaTable) -> "Baseline": ...

    @abstractmethod
    def predict(self, metadata: pd.DataFrame) -> np.ndarray: ...


class MeanBaseline(Baseline):
    def __init__(self, mode: str) -> None:
        self.mode = mode
        self.global_mean: np.ndarray | None = None
        self.means: dict[str, np.ndarray] = {}

    def fit(self, table: DeltaTable) -> "MeanBaseline":
        table.validate()
        self.global_mean = table.delta.mean(axis=0)
        if self.mode == "global":
            return self
        column = "context" if self.mode == "context" else "perturbation"
        for value, group in table.metadata.groupby(column):
            self.means[str(value)] = table.delta[group.index].mean(axis=0)
        return self

    def predict(self, metadata: pd.DataFrame) -> np.ndarray:
        assert self.global_mean is not None
        frame = metadata
        if self.mode == "global":
            return np.tile(self.global_mean, (len(frame), 1))
        column = "context" if self.mode == "context" else "perturbation"
        return np.vstack([self.means.get(str(value), self.global_mean) for value in frame[column]])


class NoChange(Baseline):
    def fit(self, table: DeltaTable) -> "NoChange":
        self.n_genes = table.delta.shape[1]
        return self

    def predict(self, metadata: pd.DataFrame) -> np.ndarray:
        return np.zeros((len(metadata), self.n_genes))


class LinearBaseline(Baseline):
    def __init__(self, low_rank: bool = False, alpha: float = 1.0) -> None:
        self.low_rank = low_rank
        self.encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.model = Ridge(alpha=alpha)
        self.pca: PCA | None = None

    def _features(self, metadata: pd.DataFrame, fit: bool = False) -> np.ndarray:
        values = metadata[["context", "perturbation"]]
        return self.encoder.fit_transform(values) if fit else self.encoder.transform(values)

    def fit(self, table: DeltaTable) -> "LinearBaseline":
        features = self._features(table.metadata, fit=True)
        target = table.delta
        if self.low_rank:
            self.pca = PCA(n_components=min(3, target.shape[0], target.shape[1]), random_state=0)
            target = self.pca.fit_transform(target)
        self.model.fit(features, target)
        return self

    def predict(self, metadata: pd.DataFrame) -> np.ndarray:
        prediction = self.model.predict(self._features(metadata))
        if self.pca is not None:
            # sklearn returns a 1-D vector when a one-component target is
            # inverse-transformed from a single-row prediction.  Preserve the
            # shared (n_units, n_genes) prediction contract for all baselines.
            prediction = np.atleast_2d(prediction)
            return self.pca.inverse_transform(prediction)
        return np.atleast_2d(prediction)


class NearestNeighborBaseline(MeanBaseline):
    """Perturbation-neighbor baseline using a predeclared family, never test labels."""

    def __init__(self) -> None:
        super().__init__("global")
        self.family_means: dict[str, np.ndarray] = {}

    def fit(self, table: DeltaTable) -> "NearestNeighborBaseline":
        super().fit(table)
        for family, group in table.metadata.groupby("perturbation_family"):
            self.family_means[str(family)] = table.delta[group.index].mean(axis=0)
        return self

    def predict(self, metadata: pd.DataFrame) -> np.ndarray:
        assert self.global_mean is not None
        return np.vstack(
            [
                self.family_means.get(str(family), self.global_mean)
                for family in metadata["perturbation_family"]
            ]
        )


def baseline_catalog() -> dict[str, Baseline]:
    return {
        "no_change": NoChange(),
        "global_mean": MeanBaseline("global"),
        "context_mean": MeanBaseline("context"),
        "perturbation_mean": MeanBaseline("perturbation"),
        "additive": LinearBaseline(low_rank=False, alpha=10.0),
        "ridge": LinearBaseline(low_rank=False, alpha=1.0),
        "low_rank": LinearBaseline(low_rank=True, alpha=1.0),
        "pathway_neighbor": NearestNeighborBaseline(),
    }
