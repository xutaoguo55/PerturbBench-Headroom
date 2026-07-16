"""Protocol capability audits for registered datasets."""

from __future__ import annotations

import json

import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.leakage import audit_split
from perturbshift_uq.splits import ContextMode, Protocol, SplitError, build_split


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
                    "split_id": "",
                    "train_cells": 0,
                    "calibration_cells": 0,
                    "test_perturbed_cells": 0,
                    "test_control_cells_exposed": 0,
                    "audit_checks": "",
                    "error": "no perturbed candidate value" if not held_out else "",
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
                rows.append(row)
    return pd.DataFrame(rows)
