"""Small deterministic fixtures for leakage, OOD, and model tests."""

from __future__ import annotations

import numpy as np
import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset


def make_synthetic_dataset(seed: int = 7, cells_per_unit: int = 4) -> PerturbationDataset:
    """Create a fixture with controls, singles, a combination, and two studies.

    The fixture is synthetic and must never be represented as biological evidence.
    """
    if cells_per_unit < 2:
        raise ValueError("cells_per_unit must be at least two")
    rng = np.random.default_rng(seed)
    rows: list[dict[str, object]] = []
    expression: list[np.ndarray] = []
    perturbation_effects = {
        "control": np.zeros(6),
        "P1": np.array([1.0, 0.5, 0.0, 0.0, 0.2, 0.0]),
        "P2": np.array([0.0, 0.0, 0.8, -0.4, 0.0, 0.3]),
        "P1+P2": np.array([1.3, 0.7, 1.0, -0.8, 0.2, 0.5]),
    }
    unit_id = 0
    for study, donor, cell_type in (("S1", "D1", "T"), ("S1", "D2", "B"), ("S2", "D3", "T")):
        context_shift = np.array([0.2 if cell_type == "T" else -0.2, 0.0, 0.1, 0.0, 0.0, 0.1])
        for perturbation in perturbation_effects:
            for replicate in ("R1", "R2"):
                for cell_index in range(cells_per_unit):
                    is_control = perturbation == "control"
                    value = (
                        5.0
                        + context_shift
                        + perturbation_effects[perturbation]
                        + rng.normal(0, 0.1, 6)
                    )
                    expression.append(value)
                    rows.append(
                        {
                            "cell_id": f"cell_{unit_id}_{cell_index}",
                            "study": study,
                            "laboratory": "L1" if study == "S1" else "L2",
                            "donor": donor,
                            "batch": f"{study}_{replicate}",
                            "cell_type": cell_type,
                            "context": f"{study}|{donor}|{cell_type}",
                            "perturbation": perturbation,
                            "perturbation_family": (
                                "family_1" if perturbation in {"P1", "P1+P2"} else "family_2"
                            ),
                            "dose": 1.0,
                            "time": 24.0,
                            "replicate": f"{study}_{donor}_{perturbation}_{replicate}",
                            "is_control": is_control,
                        }
                    )
                unit_id += 1
    dataset = PerturbationDataset(
        expression=np.vstack(expression),
        obs=pd.DataFrame(rows),
        genes=pd.DataFrame(
            {
                "gene_id": [f"GENE{i}" for i in range(1, 7)],
                "gene_symbol": [f"G{i}" for i in range(1, 7)],
            }
        ),
        dataset_id="synthetic_perturbshift",
        dataset_version="1.0.0",
    )
    dataset.validate()
    return dataset
