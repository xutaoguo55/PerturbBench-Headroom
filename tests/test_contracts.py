import numpy as np
import pandas as pd
import pytest

from perturbshift_uq.contracts import ContractError, PerturbationDataset, concatenate_datasets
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


def _minimal_dataset(dataset_id: str, offset: float = 0.0) -> PerturbationDataset:
    obs = pd.DataFrame(
        {
            "cell_id": ["cell0", "cell1"],
            "study": [dataset_id, dataset_id],
            "laboratory": ["lab", "lab"],
            "donor": ["donor", "donor"],
            "batch": ["batch", "batch"],
            "cell_type": ["K562", "K562"],
            "context": ["K562", "K562"],
            "perturbation": ["control", "P1"],
            "perturbation_family": ["none", "CRISPRi"],
            "dose": ["0", "1"],
            "time": ["24h", "24h"],
            "replicate": ["rep0", "rep1"],
            "is_control": [True, False],
        }
    )
    genes = pd.DataFrame({"gene_id": ["gene_a", "gene_b"]})
    return PerturbationDataset(
        expression=np.array([[1.0, 2.0], [3.0, 4.0]]) + offset,
        obs=obs,
        genes=genes,
        dataset_id=dataset_id,
        dataset_version="1",
    )


def test_concatenate_datasets_namespaces_cells_and_replicates() -> None:
    combined = concatenate_datasets(
        [_minimal_dataset("study_a"), _minimal_dataset("study_b", offset=10.0)],
        dataset_id="combined",
        dataset_version="1+1",
    )
    combined.validate()
    assert combined.expression.shape == (4, 2)
    assert combined.obs["source_dataset"].tolist() == [
        "study_a",
        "study_a",
        "study_b",
        "study_b",
    ]
    assert combined.obs["cell_id"].tolist() == [
        "study_a::cell0",
        "study_a::cell1",
        "study_b::cell0",
        "study_b::cell1",
    ]
    assert combined.obs["replicate"].tolist() == [
        "study_a::rep0",
        "study_a::rep1",
        "study_b::rep0",
        "study_b::rep1",
    ]
