import numpy as np
import pytest

from perturbshift_uq.contracts import ContractError
from perturbshift_uq.fixtures import make_synthetic_dataset


def test_synthetic_fixture_satisfies_contract() -> None:
    dataset = make_synthetic_dataset()
    assert dataset.n_cells == 96
    assert dataset.n_genes == 6
    assert dataset.obs["is_control"].sum() == 24


def test_duplicate_cell_ids_are_rejected() -> None:
    dataset = make_synthetic_dataset()
    corrupted = dataset.obs.copy()
    corrupted.loc[1, "cell_id"] = corrupted.loc[0, "cell_id"]
    with pytest.raises(ContractError, match="unique"):
        corrupted_dataset = type(dataset)(
            np.asarray(dataset.expression),
            corrupted,
            dataset.genes,
            dataset.dataset_id,
            dataset.dataset_version,
        )
        corrupted_dataset.validate()
