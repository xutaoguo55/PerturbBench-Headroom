"""Hard-fail leakage audits for frozen OOD splits."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.splits import ContextMode, FrozenSplit, Protocol


class LeakageError(RuntimeError):
    """Raised when a split violates its declared information-access contract."""


@dataclass(frozen=True)
class LeakageAudit:
    split_id: str
    checked: tuple[str, ...]


def _values(dataset: PerturbationDataset, indices: list[int] | np.ndarray, column: str) -> set[str]:
    return set(dataset.obs.iloc[indices][column].astype(str))


def audit_split(dataset: PerturbationDataset, split: FrozenSplit) -> LeakageAudit:
    """Validate severe leakage conditions and raise rather than warn on violations."""
    dataset.validate()
    train = split.train_indices
    calibration = split.calibration_indices
    test = split.test_perturbed_indices
    controls = split.test_control_indices
    if set(train) & set(calibration) or set(train) & set(test) or set(calibration) & set(test):
        raise LeakageError("model partitions contain overlapping cell indices")
    if set(controls) & set(train) or set(controls) & set(calibration):
        raise LeakageError("test context controls are incorrectly available to model fitting")
    if split.context_mode == ContextMode.UNAVAILABLE and len(controls):
        raise LeakageError("context-unavailable split exposes test controls")

    model_replicates = _values(dataset, list(train) + list(calibration), "replicate")
    test_replicates = _values(dataset, test, "replicate")
    if model_replicates & test_replicates:
        raise LeakageError("a perturbation replicate spans model fitting and test")

    held_columns = {
        Protocol.LEAVE_STUDY_OUT: "study",
        Protocol.LEAVE_LABORATORY_OUT: "laboratory",
        Protocol.LEAVE_DONOR_OUT: "donor",
        Protocol.LEAVE_CELL_TYPE_OUT: "cell_type",
        Protocol.LEAVE_PERTURBATION_OUT: "perturbation",
        Protocol.LEAVE_PERTURBATION_FAMILY_OUT: "perturbation_family",
        Protocol.LEAVE_COMBINATION_OUT: "perturbation",
    }
    if split.protocol in held_columns:
        held_column = held_columns[split.protocol]
        if _values(dataset, test, held_column) & _values(
            dataset, list(train) + list(calibration), held_column
        ):
            raise LeakageError(f"held-out {held_column} appears in model fitting")
    if split.protocol == Protocol.LEAVE_COMBINATION_OUT:
        if not dataset.obs.iloc[test]["perturbation"].str.contains("+", regex=False).all():
            raise LeakageError("leave-combination-out test contains a non-combination perturbation")
    if split.protocol == Protocol.NEW_CONTEXT_NEW_PERTURBATION:
        context, perturbation = split.held_out_values
        model_obs = dataset.obs.iloc[list(train) + list(calibration)]
        if (model_obs["context"] == context).any() or (
            model_obs["perturbation"] == perturbation
        ).any():
            raise LeakageError(
                "joint OOD split exposes held context or perturbation to model fitting"
            )

    return LeakageAudit(
        split_id=split.split_id,
        checked=(
            "partition_disjointness",
            "control_access_policy",
            "replicate_isolation",
            "protocol_held_out_group",
            "combination_integrity",
        ),
    )
