import numpy as np
import pytest

from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.grn import GeneNetworkPrior
from perturbshift_uq.models import ContextResidualModel, ControlContextEncoder
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.splits import ContextMode, Protocol, build_split


@pytest.mark.parametrize("kwargs", [{"rank": 0}, {"ensemble_size": 0}])
def test_context_residual_model_rejects_nonpositive_capacity(kwargs: dict[str, int]) -> None:
    with pytest.raises(ValueError, match="rank and ensemble_size"):
        ContextResidualModel(**kwargs)


def test_context_residual_model_outputs_mean_and_two_uncertainty_sources() -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    train_controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy() & (dataset.obs["study"] != "S2").to_numpy()
    )
    train_perturbed = split.train_indices[
        ~dataset.obs.iloc[split.train_indices]["is_control"].to_numpy()
    ]
    train = build_delta_table(dataset, train_perturbed, train_controls)
    test = build_delta_table(dataset, split.test_perturbed_indices, split.test_control_indices)
    output = (
        ContextResidualModel(rank=2, ensemble_size=3)
        .fit(train, dataset, train_controls)
        .predict(test.metadata)
    )
    assert output.mean.shape == test.delta.shape
    assert np.all(output.epistemic_std >= 0)
    assert np.all(output.residual_std >= 0)


def test_context_residual_model_supports_control_supported_combination_holdout() -> None:
    dataset = make_synthetic_dataset()
    target_context = "S1|D1|T"
    keep = ~(
        (dataset.obs["context"] == target_context)
        & (dataset.obs["perturbation"].isin(["P1", "P2"]))
    )
    dataset = dataset.subset(np.flatnonzero(keep.to_numpy()))
    split = build_split(dataset, Protocol.LEAVE_COMBINATION_OUT, ("P1+P2",), ContextMode.AVAILABLE)
    controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy()
        & (dataset.obs["context"] != target_context).to_numpy()
    )
    train_perturbed = split.train_indices[
        ~dataset.obs.iloc[split.train_indices]["is_control"].to_numpy()
    ]
    train = build_delta_table(dataset, train_perturbed, controls)
    test = build_delta_table(dataset, split.test_perturbed_indices, split.test_control_indices)
    output = (
        ContextResidualModel(rank=2, ensemble_size=2)
        .fit(train, dataset, controls)
        .predict(test.metadata)
    )
    assert output.mean.shape == test.delta.shape
    assert np.isfinite(output.mean).all()


def test_context_encoder_handles_one_context_without_pca_warning() -> None:
    dataset = make_synthetic_dataset(seed=3)
    context = str(dataset.obs.loc[dataset.obs["is_control"], "context"].iloc[0])
    controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy() & (dataset.obs["context"] == context).to_numpy()
    )
    encoder = ControlContextEncoder(rank=3).fit(dataset, controls)
    import pandas as pd

    transformed = encoder.transform(pd.DataFrame({"context": [context, "unknown"]}))
    assert transformed.shape == (2, 1)
    assert np.all(transformed == 0)


def test_context_residual_model_accepts_optional_grn_prior() -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    train_controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy() & (dataset.obs["study"] != "S2").to_numpy()
    )
    train_perturbed = split.train_indices[
        ~dataset.obs.iloc[split.train_indices]["is_control"].to_numpy()
    ]
    train = build_delta_table(dataset, train_perturbed, train_controls)
    prior = GeneNetworkPrior(
        genes=train.genes,
        smoothing_matrix=np.eye(len(train.genes)),
        source="unit-test identity prior",
        mapped_edges=1,
        unmapped_edges=0,
    )
    output = (
        ContextResidualModel(rank=2, ensemble_size=2, grn_prior=prior, grn_strength=0.5)
        .fit(train, dataset, train_controls)
        .predict(train.metadata)
    )
    assert output.mean.shape == train.delta.shape
