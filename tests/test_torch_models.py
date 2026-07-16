import numpy as np
import pytest

from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.splits import ContextMode, Protocol, build_split
from perturbshift_uq.torch_models import TorchContextResidualModel


def _training_tables() -> tuple[object, object, object, np.ndarray]:
    dataset = make_synthetic_dataset(seed=5)
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy() & (dataset.obs["study"] != "S2").to_numpy()
    )
    train_perturbed = split.train_indices[
        ~dataset.obs.iloc[split.train_indices]["is_control"].to_numpy()
    ]
    train = build_delta_table(dataset, train_perturbed, controls)
    test = build_delta_table(dataset, split.test_perturbed_indices, split.test_control_indices)
    return dataset, train, test, controls


def test_torch_backend_cpu_matches_prediction_contract() -> None:
    pytest.importorskip("torch")
    dataset, train, test, controls = _training_tables()
    model = TorchContextResidualModel(
        rank=2, ensemble_size=2, epochs=2, batch_size=4, device="cpu"
    ).fit(train, dataset, controls, seed=3)
    output = model.predict(test.metadata)
    assert model.device_name == "cpu"
    assert output.mean.shape == test.delta.shape
    assert output.epistemic_std.shape == test.delta.shape
    assert output.residual_std.shape == test.delta.shape
    assert np.isfinite(output.mean).all()
    assert np.all(output.residual_std > 0)


def test_torch_backend_rejects_unavailable_cuda() -> None:
    torch = pytest.importorskip("torch")
    if torch.cuda.is_available():
        pytest.skip("CUDA is available; unavailable-device guard is not applicable")
    dataset, train, _, controls = _training_tables()
    with pytest.raises(RuntimeError, match="CUDA was requested"):
        TorchContextResidualModel(epochs=1, device="cuda").fit(train, dataset, controls)


def test_torch_backend_mps_contract_when_available() -> None:
    torch = pytest.importorskip("torch")
    if not hasattr(torch.backends, "mps") or not torch.backends.mps.is_available():
        pytest.skip("MPS is unavailable")
    dataset, train, test, controls = _training_tables()
    model = TorchContextResidualModel(
        rank=1, ensemble_size=1, epochs=1, batch_size=4, device="mps"
    ).fit(train, dataset, controls, seed=4)
    output = model.predict(test.metadata)
    assert model.device_name == "mps"
    assert output.mean.shape == test.delta.shape
    assert np.isfinite(output.mean).all()
