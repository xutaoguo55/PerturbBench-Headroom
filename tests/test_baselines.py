import numpy as np
import pytest

from perturbshift_uq.baselines import baseline_catalog
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.splits import ContextMode, Protocol, build_split


@pytest.fixture()
def tables() -> tuple[object, object]:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    train_perturbed = split.train_indices[
        ~dataset.obs.iloc[split.train_indices]["is_control"].to_numpy()
    ]
    # The baseline unit contract uses all non-held controls for training targets.
    train_controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy() & (dataset.obs["study"] != "S2").to_numpy()
    )
    train = build_delta_table(dataset, train_perturbed, train_controls)
    test = build_delta_table(dataset, split.test_perturbed_indices, split.test_control_indices)
    return train, test


@pytest.mark.parametrize("name", list(baseline_catalog()))
def test_each_baseline_uses_shared_contract_and_shape(
    name: str, tables: tuple[object, object]
) -> None:
    train, test = tables
    prediction = baseline_catalog()[name].fit(train).predict(test.metadata)
    assert prediction.shape == test.delta.shape
    assert np.isfinite(prediction).all()


def test_low_rank_baseline_preserves_single_row_shape(tables: tuple[object, object]) -> None:
    train, test = tables
    prediction = baseline_catalog()["low_rank"].fit(train).predict(test.metadata.iloc[:1])
    assert prediction.shape == (1, train.delta.shape[1])
