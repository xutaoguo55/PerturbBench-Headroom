"""Auditable optional gene-network priors.

GRNs are treated as soft external priors, never as ground-truth perturbation
labels or complete regulatory maps.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


class GRNError(ValueError):
    """Raised when a gene-network prior cannot be audited or applied."""


@dataclass(frozen=True)
class GeneNetworkPrior:
    genes: tuple[str, ...]
    smoothing_matrix: np.ndarray
    source: str
    mapped_edges: int
    unmapped_edges: int

    def smooth(self, values: np.ndarray, strength: float) -> np.ndarray:
        """Blend gene-level values with neighbor-smoothed values."""
        if not 0.0 <= strength <= 1.0:
            raise GRNError("GRN strength must be between zero and one")
        if values.ndim != 2 or values.shape[1] != len(self.genes):
            raise GRNError("values are not aligned to the GRN gene set")
        if strength == 0.0:
            return values
        smoothed = values @ self.smoothing_matrix
        return (1.0 - strength) * values + strength * smoothed


def load_gene_network_prior(path: Path, genes: tuple[str, ...], source: str) -> GeneNetworkPrior:
    """Load a CSV edge list and align it to the frozen model gene order.

    Required columns are `source` and `target`; optional `weight` values must be
    finite and non-negative. Unmapped edges are counted and ignored. If no edge
    maps to the model gene set, the prior is rejected.
    """
    if not source:
        raise GRNError("GRN source description is required")
    frame = pd.read_csv(path)
    required = {"source", "target"}
    missing = required.difference(frame.columns)
    if missing:
        raise GRNError(f"GRN edge list missing columns: {', '.join(sorted(missing))}")
    if not genes:
        raise GRNError("gene order is empty")
    gene_to_index = {gene: index for index, gene in enumerate(genes)}
    adjacency = np.eye(len(genes), dtype=float)
    mapped = 0
    unmapped = 0
    if "weight" not in frame.columns:
        frame = frame.assign(weight=1.0)
    edge_values = frame[["source", "target", "weight"]].to_numpy(dtype=object)
    for regulator_value, target_value, weight_value in edge_values:
        regulator = str(regulator_value)
        target = str(target_value)
        try:
            weight = float(weight_value)
        except (TypeError, ValueError) as error:
            raise GRNError("GRN weights must be numeric") from error
        if not np.isfinite(weight) or weight < 0:
            raise GRNError("GRN weights must be finite and non-negative")
        if regulator not in gene_to_index or target not in gene_to_index:
            unmapped += 1
            continue
        if weight == 0:
            continue
        regulator_index = gene_to_index[regulator]
        target_index = gene_to_index[target]
        adjacency[regulator_index, target_index] += weight
        adjacency[target_index, regulator_index] += weight
        mapped += 1
    if mapped == 0:
        raise GRNError("GRN edge list has no edges mapped to the model gene set")
    smoothing = adjacency / adjacency.sum(axis=1, keepdims=True)
    return GeneNetworkPrior(
        genes=genes,
        smoothing_matrix=smoothing,
        source=source,
        mapped_edges=mapped,
        unmapped_edges=unmapped,
    )
