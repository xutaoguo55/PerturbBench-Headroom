"""Canonical, validation-first data contracts for perturbation datasets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

REQUIRED_OBSERVATION_COLUMNS = (
    "cell_id",
    "study",
    "laboratory",
    "donor",
    "batch",
    "cell_type",
    "context",
    "perturbation",
    "perturbation_family",
    "dose",
    "time",
    "replicate",
    "is_control",
)


class ContractError(ValueError):
    """Raised when a dataset cannot satisfy the common data contract."""


@dataclass(frozen=True)
class PerturbationDataset:
    """Expression matrix with canonical observation and gene metadata.

    Rows are cells and columns are genes. This lightweight contract is deliberately
    AnnData-compatible without requiring AnnData in CPU-only unit tests.
    """

    expression: np.ndarray
    obs: pd.DataFrame
    genes: pd.DataFrame
    dataset_id: str
    dataset_version: str

    def validate(self) -> None:
        if self.expression.ndim != 2:
            raise ContractError("expression must be a two-dimensional cell-by-gene matrix")
        if self.expression.shape[0] != len(self.obs):
            raise ContractError("expression row count must equal obs row count")
        if self.expression.shape[1] != len(self.genes):
            raise ContractError("expression column count must equal genes row count")
        missing = sorted(set(REQUIRED_OBSERVATION_COLUMNS).difference(self.obs.columns))
        if missing:
            raise ContractError(f"obs is missing required columns: {', '.join(missing)}")
        if "gene_id" not in self.genes.columns:
            raise ContractError("genes must contain gene_id")
        if self.obs["cell_id"].duplicated().any():
            raise ContractError("cell_id values must be unique")
        if self.genes["gene_id"].duplicated().any():
            raise ContractError("gene_id values must be unique after mapping")
        if self.obs["is_control"].isna().any():
            raise ContractError("is_control must be defined for every cell")
        if not self.obs["is_control"].astype(bool).any():
            raise ContractError("at least one control cell is required")
        if not np.isfinite(self.expression).all():
            raise ContractError("expression contains non-finite values")

    @property
    def n_cells(self) -> int:
        return int(self.expression.shape[0])

    @property
    def n_genes(self) -> int:
        return int(self.expression.shape[1])

    def subset(self, indices: Sequence[int]) -> "PerturbationDataset":
        selected = np.asarray(indices, dtype=int)
        return PerturbationDataset(
            expression=self.expression[selected],
            obs=self.obs.iloc[selected].reset_index(drop=True).copy(),
            genes=self.genes.copy(),
            dataset_id=self.dataset_id,
            dataset_version=self.dataset_version,
        )


def require_columns(frame: pd.DataFrame, columns: Iterable[str], name: str) -> None:
    """Validate a tabular input before it becomes a model artifact."""
    missing = sorted(set(columns).difference(frame.columns))
    if missing:
        raise ContractError(f"{name} is missing columns: {', '.join(missing)}")
