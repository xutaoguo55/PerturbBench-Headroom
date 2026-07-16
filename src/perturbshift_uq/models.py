"""Small context-conditioned residual models for fair baseline comparisons."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.preprocessing import OneHotEncoder

from perturbshift_uq.baselines import Baseline, MeanBaseline
from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.grn import GeneNetworkPrior
from perturbshift_uq.pseudobulk import DeltaTable


@dataclass(frozen=True)
class PredictiveDistribution:
    mean: np.ndarray
    epistemic_std: np.ndarray
    residual_std: np.ndarray


class ControlContextEncoder:
    """Control-only context representation; no perturbed observations are consumed."""

    def __init__(self, rank: int = 3) -> None:
        self.rank = rank
        self.context_means: dict[str, np.ndarray] = {}
        self.global_mean: np.ndarray | None = None
        self.pca: PCA | None = None
        self.output_rank = rank

    def fit(
        self,
        dataset: PerturbationDataset,
        control_indices: np.ndarray,
        representation_control_indices: np.ndarray | None = None,
    ) -> "ControlContextEncoder":
        fit_controls = dataset.obs.iloc[control_indices]
        if fit_controls.empty:
            raise ValueError("context encoder requires at least one control cell")
        if not fit_controls["is_control"].astype(bool).all():
            raise ValueError("context encoder accepts control cells only")
        representation_indices = (
            control_indices
            if representation_control_indices is None
            else representation_control_indices
        )
        representation_controls = dataset.obs.iloc[representation_indices]
        if representation_controls.empty or not representation_controls["is_control"].astype(
            bool
        ).all():
            raise ValueError("context representation accepts control cells only")
        self.context_means = {
            str(context): dataset.expression[group.index].mean(axis=0)
            for context, group in representation_controls.groupby("context")
        }
        fit_context_means = {
            str(context): dataset.expression[group.index].mean(axis=0)
            for context, group in fit_controls.groupby("context")
        }
        matrix = np.vstack(list(fit_context_means.values()))
        self.global_mean = matrix.mean(axis=0)
        if matrix.shape[0] == 1:
            self.pca = None
            self.output_rank = 1
            return self
        self.output_rank = min(self.rank, matrix.shape[0], matrix.shape[1])
        self.pca = PCA(
            n_components=self.output_rank, random_state=0
        )
        self.pca.fit(matrix)
        return self

    def transform(self, metadata: pd.DataFrame) -> np.ndarray:
        assert self.global_mean is not None
        matrix = np.vstack(
            [self.context_means.get(str(value), self.global_mean) for value in metadata["context"]]
        )
        if self.pca is None:
            return np.zeros((len(metadata), self.output_rank))
        return self.pca.transform(matrix)


class ContextResidualModel:
    """Baseline plus low-rank context-by-perturbation residual ensemble."""

    def __init__(
        self,
        baseline: Baseline | None = None,
        rank: int = 3,
        ensemble_size: int = 3,
        grn_prior: GeneNetworkPrior | None = None,
        grn_strength: float = 0.0,
    ) -> None:
        self.baseline = baseline or MeanBaseline("global")
        if rank <= 0 or ensemble_size <= 0:
            raise ValueError("rank and ensemble_size must be positive")
        self.rank = rank
        self.ensemble_size = ensemble_size
        if not 0.0 <= grn_strength <= 1.0:
            raise ValueError("grn_strength must be between zero and one")
        self.grn_prior = grn_prior
        self.grn_strength = grn_strength
        self.context_encoder = ControlContextEncoder(rank)
        self.perturbation_encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.models: list[Ridge] = []
        self.residual_std: np.ndarray | None = None

    def _features(self, metadata: pd.DataFrame, fit: bool = False) -> np.ndarray:
        context = self.context_encoder.transform(metadata)
        perturbation = metadata[["perturbation"]]
        encoded = (
            self.perturbation_encoder.fit_transform(perturbation)
            if fit
            else self.perturbation_encoder.transform(perturbation)
        )
        interaction = np.einsum("ij,ik->ijk", context, encoded).reshape(len(metadata), -1)
        return np.hstack((context, encoded, interaction))

    def fit(
        self,
        table: DeltaTable,
        dataset: PerturbationDataset,
        training_control_indices: np.ndarray,
        seed: int = 0,
        context_control_indices: np.ndarray | None = None,
    ) -> "ContextResidualModel":
        self.baseline.fit(table)
        self.context_encoder.fit(dataset, training_control_indices, context_control_indices)
        features = self._features(table.metadata, fit=True)
        residual = table.delta - self.baseline.predict(table.metadata)
        self.residual_std = residual.std(axis=0, ddof=1)
        if self.grn_prior is not None and self.grn_prior.genes != table.genes:
            raise ValueError("GRN prior gene order does not match the training table")
        rng = np.random.default_rng(seed)
        self.models = []
        for member in range(self.ensemble_size):
            sampled = rng.choice(len(table.metadata), size=len(table.metadata), replace=True)
            model = Ridge(alpha=1.0 + member)
            model.fit(features[sampled], residual[sampled])
            self.models.append(model)
        return self

    def predict(self, metadata: pd.DataFrame) -> PredictiveDistribution:
        if not self.models or self.residual_std is None:
            raise RuntimeError("model must be fit before prediction")
        features = self._features(metadata)
        members = np.stack([model.predict(features) for model in self.models])
        if self.grn_prior is not None:
            members = np.stack(
                [self.grn_prior.smooth(member, self.grn_strength) for member in members]
            )
        return PredictiveDistribution(
            mean=self.baseline.predict(metadata) + members.mean(axis=0),
            epistemic_std=members.std(axis=0, ddof=0),
            residual_std=np.tile(self.residual_std, (len(metadata), 1)),
        )
