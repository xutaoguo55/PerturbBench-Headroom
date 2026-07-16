"""Protocol capability audits for registered datasets."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.leakage import audit_split
from perturbshift_uq.pseudobulk import missing_control_contexts
from perturbshift_uq.splits import ContextMode, FrozenSplit, Protocol, SplitError, build_split


def protocol_candidates(
    dataset: PerturbationDataset,
) -> dict[Protocol, tuple[tuple[str, ...], ...]]:
    """Enumerate declared held-out groups from perturbed cells only."""
    dataset.validate()
    perturbed = dataset.obs.loc[~dataset.obs["is_control"].astype(bool)].copy()

    def values(column: str) -> tuple[tuple[str, ...], ...]:
        return tuple((str(value),) for value in sorted(perturbed[column].astype(str).unique()))

    combinations = tuple(
        (value,)
        for value in sorted(perturbed["perturbation"].astype(str).unique())
        if "+" in value
    )
    joint = tuple(
        (context, perturbation)
        for context, perturbation in sorted(
            set(zip(perturbed["context"].astype(str), perturbed["perturbation"].astype(str)))
        )
    )
    return {
        Protocol.LEAVE_STUDY_OUT: values("study"),
        Protocol.LEAVE_LABORATORY_OUT: values("laboratory"),
        Protocol.LEAVE_DONOR_OUT: values("donor"),
        Protocol.LEAVE_CELL_TYPE_OUT: values("cell_type"),
        Protocol.LEAVE_PERTURBATION_OUT: values("perturbation"),
        Protocol.LEAVE_PERTURBATION_FAMILY_OUT: values("perturbation_family"),
        Protocol.LEAVE_COMBINATION_OUT: combinations,
        Protocol.NEW_CONTEXT_NEW_PERTURBATION: joint,
    }


def audit_protocol_matrix(dataset: PerturbationDataset, seed: int = 0) -> pd.DataFrame:
    """Audit every available held-out value under both context access policies.

    Unsupported cases are data-capability findings, not leakage warnings. A leakage
    violation from a constructed split is deliberately not caught and aborts the audit.
    """
    rows: list[dict[str, object]] = []
    for protocol, candidates in protocol_candidates(dataset).items():
        candidate_values = candidates or ((),)
        for held_out in candidate_values:
            for context_mode in ContextMode:
                row: dict[str, object] = {
                    "protocol": protocol.value,
                    "held_out_values": json.dumps(list(held_out)),
                    "context_mode": context_mode.value,
                    "status": "unsupported" if not held_out else "pending",
                    "prediction_status": "unsupported" if not held_out else "pending",
                    "split_id": "",
                    "train_cells": 0,
                    "calibration_cells": 0,
                    "test_perturbed_cells": 0,
                    "test_control_cells_exposed": 0,
                    "audit_checks": "",
                    "error": "no perturbed candidate value" if not held_out else "",
                    "prediction_error": "no perturbed candidate value" if not held_out else "",
                }
                if held_out:
                    try:
                        split = build_split(dataset, protocol, held_out, context_mode, seed=seed)
                    except SplitError as error:
                        row["status"] = "unsupported"
                        row["error"] = str(error)
                    else:
                        audit = audit_split(dataset, split)
                        row.update(
                            {
                                "status": "supported",
                                "split_id": split.split_id,
                                "train_cells": len(split.train_indices),
                                "calibration_cells": len(split.calibration_indices),
                                "test_perturbed_cells": len(split.test_perturbed_indices),
                                "test_control_cells_exposed": len(split.test_control_indices),
                                "audit_checks": ";".join(audit.checked),
                            }
                        )
                        evaluation_controls = _evaluation_controls(dataset, split)
                        training_controls = np.flatnonzero(
                            dataset.obs["is_control"].astype(bool).to_numpy()
                        )
                        training_controls = np.setdiff1d(
                            training_controls, evaluation_controls, assume_unique=False
                        )
                        train_perturbed = split.train_indices[
                            ~dataset.obs.iloc[split.train_indices]["is_control"].astype(bool).to_numpy()
                        ]
                        calibration_perturbed = split.calibration_indices[
                            ~dataset.obs.iloc[split.calibration_indices]["is_control"]
                            .astype(bool)
                            .to_numpy()
                        ]
                        missing = sorted(
                            set(
                                missing_control_contexts(
                                    dataset, train_perturbed, training_controls
                                )
                            )
                            | set(
                                missing_control_contexts(
                                    dataset, calibration_perturbed, training_controls
                                )
                            )
                        )
                        if missing:
                            row["prediction_status"] = "unsupported"
                            row["prediction_error"] = (
                                "training/calibration delta construction lacks controls for "
                                + json.dumps(missing)
                            )
                        else:
                            row["prediction_status"] = "supported"
                            row["prediction_error"] = ""
                rows.append(row)
    return pd.DataFrame(rows)


def _evaluation_controls(
    dataset: PerturbationDataset, split: FrozenSplit
) -> np.ndarray:
    """Return controls needed for offline test labels, including unavailable mode."""
    is_control = dataset.obs["is_control"].astype(bool).to_numpy()
    if split.protocol in {
        Protocol.LEAVE_STUDY_OUT,
        Protocol.LEAVE_LABORATORY_OUT,
        Protocol.LEAVE_DONOR_OUT,
        Protocol.LEAVE_CELL_TYPE_OUT,
    }:
        column = {
            Protocol.LEAVE_STUDY_OUT: "study",
            Protocol.LEAVE_LABORATORY_OUT: "laboratory",
            Protocol.LEAVE_DONOR_OUT: "donor",
            Protocol.LEAVE_CELL_TYPE_OUT: "cell_type",
        }[split.protocol]
        return np.flatnonzero(
            is_control & dataset.obs[column].isin(split.held_out_values).to_numpy()
        )
    contexts = set(dataset.obs.iloc[split.test_perturbed_indices]["context"])
    return np.flatnonzero(is_control & dataset.obs["context"].isin(contexts).to_numpy())
