"""Frozen group-level OOD splits with explicit test-time control access."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np

from perturbshift_uq.contracts import PerturbationDataset


class SplitError(ValueError):
    """Raised when a requested OOD protocol cannot form non-empty partitions."""


class Protocol(str, Enum):
    LEAVE_STUDY_OUT = "leave-study-out"
    LEAVE_LABORATORY_OUT = "leave-laboratory-out"
    LEAVE_DONOR_OUT = "leave-donor-out"
    LEAVE_CELL_TYPE_OUT = "leave-cell-type-out"
    LEAVE_PERTURBATION_OUT = "leave-perturbation-out"
    LEAVE_PERTURBATION_FAMILY_OUT = "leave-perturbation-family-out"
    LEAVE_COMBINATION_OUT = "leave-combination-out"
    NEW_CONTEXT_NEW_PERTURBATION = "new-context-new-perturbation"


class ContextMode(str, Enum):
    AVAILABLE = "context-available"
    UNAVAILABLE = "context-unavailable"


@dataclass(frozen=True)
class FrozenSplit:
    protocol: Protocol
    context_mode: ContextMode
    train_indices: np.ndarray
    calibration_indices: np.ndarray
    test_perturbed_indices: np.ndarray
    test_control_indices: np.ndarray
    held_out_values: tuple[str, ...]
    split_id: str

    def all_model_indices(self) -> np.ndarray:
        return np.concatenate((self.train_indices, self.calibration_indices))


def _held_mask(
    dataset: PerturbationDataset, protocol: Protocol, held_out_values: tuple[str, ...]
) -> np.ndarray:
    obs = dataset.obs
    if protocol == Protocol.LEAVE_STUDY_OUT:
        return obs["study"].isin(held_out_values).to_numpy()
    if protocol == Protocol.LEAVE_LABORATORY_OUT:
        return obs["laboratory"].isin(held_out_values).to_numpy()
    if protocol == Protocol.LEAVE_DONOR_OUT:
        return obs["donor"].isin(held_out_values).to_numpy()
    if protocol == Protocol.LEAVE_CELL_TYPE_OUT:
        return obs["cell_type"].isin(held_out_values).to_numpy()
    if protocol == Protocol.LEAVE_PERTURBATION_OUT:
        return obs["perturbation"].isin(held_out_values).to_numpy()
    if protocol == Protocol.LEAVE_PERTURBATION_FAMILY_OUT:
        return obs["perturbation_family"].isin(held_out_values).to_numpy()
    if protocol == Protocol.LEAVE_COMBINATION_OUT:
        is_combination = obs["perturbation"].str.contains("+", regex=False)
        return (is_combination & obs["perturbation"].isin(held_out_values)).to_numpy()
    if protocol == Protocol.NEW_CONTEXT_NEW_PERTURBATION:
        context, perturbation = held_out_values
        return ((obs["context"] == context) & (obs["perturbation"] == perturbation)).to_numpy()
    raise SplitError(f"unsupported protocol: {protocol}")


def build_split(
    dataset: PerturbationDataset,
    protocol: Protocol,
    held_out_values: tuple[str, ...],
    context_mode: ContextMode,
    seed: int = 0,
    calibration_fraction: float = 0.2,
) -> FrozenSplit:
    """Build a split without ever assigning a perturbation replicate to two model partitions."""
    dataset.validate()
    if not 0.0 < calibration_fraction < 0.5:
        raise SplitError("calibration_fraction must be between zero and 0.5")
    held = _held_mask(dataset, protocol, held_out_values)
    is_control = dataset.obs["is_control"].astype(bool).to_numpy()
    test_perturbed = np.flatnonzero(held & ~is_control)
    if not len(test_perturbed):
        raise SplitError("held-out definition contains no perturbed test cells")

    if protocol in {
        Protocol.LEAVE_STUDY_OUT,
        Protocol.LEAVE_LABORATORY_OUT,
        Protocol.LEAVE_DONOR_OUT,
        Protocol.LEAVE_CELL_TYPE_OUT,
    }:
        control_mask = held & is_control
    else:
        test_contexts = set(dataset.obs.iloc[test_perturbed]["context"])
        control_mask = dataset.obs["context"].isin(test_contexts).to_numpy() & is_control
    test_controls = (
        np.flatnonzero(control_mask)
        if context_mode == ContextMode.AVAILABLE
        else np.array([], dtype=int)
    )

    excluded = held | control_mask
    if protocol == Protocol.NEW_CONTEXT_NEW_PERTURBATION:
        context, perturbation = held_out_values
        # A joint OOD task must not learn either the new context or new perturbation
        # from a different pairing. The test target remains their intersection.
        excluded |= (
            (dataset.obs["context"] == context) | (dataset.obs["perturbation"] == perturbation)
        ).to_numpy()
    candidate = np.flatnonzero(~excluded)
    if not len(candidate):
        raise SplitError("no training candidates remain after holding out test data and controls")

    # Calibration is replicate-grouped, so a replicate is never split between fit and calibration.
    candidate_replicates = np.array(sorted(set(dataset.obs.iloc[candidate]["replicate"])))
    rng = np.random.default_rng(seed)
    rng.shuffle(candidate_replicates)
    calibration_count = max(1, int(round(len(candidate_replicates) * calibration_fraction)))
    calibration_replicates = set(candidate_replicates[:calibration_count])
    calibration = np.flatnonzero(
        dataset.obs["replicate"].isin(calibration_replicates).to_numpy() & ~excluded
    )
    train = np.setdiff1d(candidate, calibration, assume_unique=False)
    if not len(train) or not len(calibration):
        raise SplitError("training or calibration partition is empty")

    return FrozenSplit(
        protocol=protocol,
        context_mode=context_mode,
        train_indices=train,
        calibration_indices=calibration,
        test_perturbed_indices=test_perturbed,
        test_control_indices=test_controls,
        held_out_values=held_out_values,
        split_id=f"{protocol.value}__{'-'.join(held_out_values)}__seed{seed}",
    )
