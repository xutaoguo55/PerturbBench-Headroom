"""Optional PyTorch backend for the context-conditioned residual model.

The backend is deliberately small and mirrors the sklearn model's data contract. It is
not imported by the default CPU path, so installing PyTorch is optional.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder

from perturbshift_uq.baselines import Baseline, MeanBaseline
from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.grn import GeneNetworkPrior
from perturbshift_uq.models import ControlContextEncoder, PredictiveDistribution
from perturbshift_uq.pseudobulk import DeltaTable


def _torch_modules() -> tuple[Any, Any, Any]:
    try:
        import torch
        from torch import nn
        from torch.utils.data import DataLoader, TensorDataset
    except ImportError as error:  # pragma: no cover - depends on optional dependency
        raise ImportError(
            "TorchContextResidualModel requires the optional dependency `torch`"
        ) from error
    return torch, nn, (DataLoader, TensorDataset)


class TorchContextResidualModel:
    """Small trainable residual network with optional CUDA or Apple MPS execution.

    The model predicts a residual mean and log variance. Ensemble member variation
    provides epistemic uncertainty and the learned variance head provides residual
    uncertainty. All context features are fitted from the supplied control indices.
    """

    def __init__(
        self,
        baseline: Baseline | None = None,
        rank: int = 3,
        ensemble_size: int = 3,
        hidden_size: int | None = None,
        epochs: int = 100,
        learning_rate: float = 1e-2,
        batch_size: int = 32,
        device: str = "auto",
        grn_prior: GeneNetworkPrior | None = None,
        grn_strength: float = 0.0,
    ) -> None:
        if rank <= 0 or ensemble_size <= 0 or epochs <= 0 or batch_size <= 0:
            raise ValueError("rank, ensemble_size, epochs, and batch_size must be positive")
        if learning_rate <= 0:
            raise ValueError("learning_rate must be positive")
        if device not in {"auto", "cpu", "cuda", "mps"}:
            raise ValueError("device must be auto, cpu, cuda, or mps")
        if not 0.0 <= grn_strength <= 1.0:
            raise ValueError("grn_strength must be between zero and one")
        self.baseline = baseline or MeanBaseline("global")
        self.rank = rank
        self.ensemble_size = ensemble_size
        self.hidden_size = hidden_size or max(8, rank * 4)
        self.epochs = epochs
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.requested_device = device
        self.grn_prior = grn_prior
        self.grn_strength = grn_strength
        self.context_encoder = ControlContextEncoder(rank)
        self.perturbation_encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.models: list[Any] = []
        self.device_name: str | None = None
        self.genes: tuple[str, ...] | None = None

    def _device(self, torch: Any) -> Any:
        if self.requested_device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but torch.cuda.is_available() is false")
        mps_available = bool(
            hasattr(torch.backends, "mps") and torch.backends.mps.is_available()
        )
        if self.requested_device == "mps" and not mps_available:
            raise RuntimeError("MPS was requested but torch.backends.mps.is_available() is false")
        if self.requested_device == "cuda" or (
            self.requested_device == "auto" and torch.cuda.is_available()
        ):
            name = "cuda"
        elif self.requested_device == "mps" or (self.requested_device == "auto" and mps_available):
            name = "mps"
        else:
            name = "cpu"
        self.device_name = name
        return torch.device(name)

    def _features(self, metadata: pd.DataFrame, fit: bool = False) -> np.ndarray:
        context = self.context_encoder.transform(metadata)
        encoded = (
            self.perturbation_encoder.fit_transform(metadata[["perturbation"]])
            if fit
            else self.perturbation_encoder.transform(metadata[["perturbation"]])
        )
        interaction = np.einsum("ij,ik->ijk", context, encoded).reshape(len(metadata), -1)
        return np.hstack((context, encoded, interaction)).astype(np.float32)

    def fit(
        self,
        table: DeltaTable,
        dataset: PerturbationDataset,
        training_control_indices: np.ndarray,
        seed: int = 0,
        context_control_indices: np.ndarray | None = None,
    ) -> "TorchContextResidualModel":
        torch, nn, data_utils = _torch_modules()
        DataLoader, TensorDataset = data_utils
        self.baseline.fit(table)
        self.context_encoder.fit(dataset, training_control_indices, context_control_indices)
        features = self._features(table.metadata, fit=True)
        target = (table.delta - self.baseline.predict(table.metadata)).astype(np.float32)
        self.genes = table.genes
        if self.grn_prior is not None and self.grn_prior.genes != table.genes:
            raise ValueError("GRN prior gene order does not match the training table")
        device = self._device(torch)
        input_size = features.shape[1]
        output_size = target.shape[1]
        self.models = []
        for member in range(self.ensemble_size):
            torch.manual_seed(seed + member)
            network = nn.Sequential(
                nn.Linear(input_size, self.hidden_size),
                nn.ReLU(),
                nn.Linear(self.hidden_size, output_size * 2),
            ).to(device)
            optimizer = torch.optim.Adam(network.parameters(), lr=self.learning_rate)
            rng = np.random.default_rng(seed + member)
            sampled = rng.choice(len(features), size=len(features), replace=True)
            x = torch.as_tensor(features[sampled], device=device)
            y = torch.as_tensor(target[sampled], device=device)
            loader = DataLoader(TensorDataset(x, y), batch_size=self.batch_size, shuffle=True)
            network.train()
            for _ in range(self.epochs):
                for batch_x, batch_y in loader:
                    output = network(batch_x)
                    mean, log_var = output.chunk(2, dim=1)
                    log_var = log_var.clamp(-10.0, 5.0)
                    loss = 0.5 * (log_var + (batch_y - mean).pow(2) * torch.exp(-log_var)).mean()
                    optimizer.zero_grad()
                    loss.backward()
                    optimizer.step()
            network.eval()
            self.models.append(network)
        return self

    def predict(self, metadata: pd.DataFrame) -> PredictiveDistribution:
        if not self.models or self.device_name is None:
            raise RuntimeError("model must be fit before prediction")
        torch, _, _ = _torch_modules()
        features = torch.as_tensor(self._features(metadata), device=self.models[0][0].weight.device)
        means: list[np.ndarray] = []
        variances: list[np.ndarray] = []
        with torch.no_grad():
            for network in self.models:
                mean, log_var = network(features).chunk(2, dim=1)
                member = mean.detach().cpu().numpy()
                if self.grn_prior is not None:
                    member = self.grn_prior.smooth(member, self.grn_strength)
                means.append(member)
                variances.append(np.exp(log_var.clamp(-10.0, 5.0).detach().cpu().numpy()))
        residual_mean = np.stack(means)
        residual_variance = np.stack(variances)
        return PredictiveDistribution(
            mean=self.baseline.predict(metadata) + residual_mean.mean(axis=0),
            epistemic_std=residual_mean.std(axis=0),
            residual_std=np.sqrt(residual_variance.mean(axis=0)),
        )
