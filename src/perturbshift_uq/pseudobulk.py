"""Construct matched perturbation-context pseudobulk delta targets."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset


class PseudobulkError(ValueError):
    """Raised when a perturbation group has no permitted matched controls."""


def missing_control_contexts(
    dataset: PerturbationDataset,
    perturbed_indices: np.ndarray,
    control_indices: np.ndarray,
) -> tuple[str, ...]:
    """Return contexts in ``perturbed_indices`` absent from permitted controls."""
    required = set(dataset.obs.iloc[perturbed_indices]["context"].astype(str))
    available = set(dataset.obs.iloc[control_indices]["context"].astype(str))
    return tuple(sorted(required - available))


@dataclass(frozen=True)
class DeltaTable:
    metadata: pd.DataFrame
    delta: np.ndarray
    genes: tuple[str, ...]

    def validate(self) -> None:
        if len(self.metadata) != len(self.delta):
            raise PseudobulkError("metadata and delta row counts differ")
        if self.delta.ndim != 2 or self.delta.shape[1] != len(self.genes):
            raise PseudobulkError("delta shape is incompatible with genes")


def build_delta_table(
    dataset: PerturbationDataset, perturbed_indices: np.ndarray, control_indices: np.ndarray
) -> DeltaTable:
    """Aggregate each context-perturbation-replicate against permitted controls."""
    dataset.validate()
    perturbed = dataset.obs.iloc[perturbed_indices].copy()
    controls = dataset.obs.iloc[control_indices].copy()
    if perturbed["is_control"].astype(bool).any() or not controls["is_control"].astype(bool).all():
        raise PseudobulkError("perturbed and control indices violate their declared roles")
    if not len(controls):
        raise PseudobulkError("delta targets require matched controls")
    control_means = {
        context: dataset.expression[controls.index[controls["context"] == context]].mean(axis=0)
        for context in sorted(set(controls["context"]))
    }
    rows: list[dict[str, object]] = []
    deltas: list[np.ndarray] = []
    for (_, context, _perturbation, _replicate), group in perturbed.groupby(
        ["study", "context", "perturbation", "replicate"], sort=True
    ):
        if context not in control_means:
            raise PseudobulkError(f"no permitted control for context {context}")
        rows.append(group.iloc[0].to_dict())
        deltas.append(dataset.expression[group.index].mean(axis=0) - control_means[context])
    table = DeltaTable(
        metadata=pd.DataFrame(rows).reset_index(drop=True),
        delta=np.vstack(deltas),
        genes=tuple(dataset.genes["gene_id"]),
    )
    table.validate()
    return table
