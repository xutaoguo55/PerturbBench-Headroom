from dataclasses import replace

import pytest

from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.leakage import LeakageError, audit_split
from perturbshift_uq.ood_audit import audit_protocol_matrix
from perturbshift_uq.splits import ContextMode, Protocol, build_split


@pytest.mark.parametrize(
    ("protocol", "held"),
    [
        (Protocol.LEAVE_STUDY_OUT, ("S2",)),
        (Protocol.LEAVE_LABORATORY_OUT, ("L2",)),
        (Protocol.LEAVE_DONOR_OUT, ("D3",)),
        (Protocol.LEAVE_CELL_TYPE_OUT, ("B",)),
        (Protocol.LEAVE_PERTURBATION_OUT, ("P2",)),
        (Protocol.LEAVE_PERTURBATION_FAMILY_OUT, ("family_2",)),
        (Protocol.LEAVE_COMBINATION_OUT, ("P1+P2",)),
        (Protocol.NEW_CONTEXT_NEW_PERTURBATION, ("S2|D3|T", "P2")),
    ],
)
def test_required_ood_protocols_pass_hard_audit(protocol: Protocol, held: tuple[str, ...]) -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, protocol, held, ContextMode.AVAILABLE)
    assert audit_split(dataset, split).split_id == split.split_id
    assert len(split.test_control_indices) > 0


def test_context_unavailable_exposes_no_controls() -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.UNAVAILABLE)
    assert len(split.test_control_indices) == 0
    audit_split(dataset, split)


def test_replicate_leakage_is_a_hard_failure() -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    invalid = replace(
        split,
        train_indices=split.test_perturbed_indices[:2],
        test_perturbed_indices=split.test_perturbed_indices[2:],
    )
    with pytest.raises(LeakageError, match="replicate"):
        audit_split(dataset, invalid)


def test_protocol_capability_audit_covers_all_protocols_and_modes() -> None:
    dataset = make_synthetic_dataset()
    results = audit_protocol_matrix(dataset, seed=0)
    assert set(results["protocol"]) == {protocol.value for protocol in Protocol}
    assert set(results["context_mode"]) == {mode.value for mode in ContextMode}
    assert (results["status"] == "supported").all()
    assert results["audit_checks"].str.contains("partition_disjointness").all()
    combination = results[results["protocol"] == Protocol.LEAVE_COMBINATION_OUT.value]
    assert (combination["prediction_status"] == "unsupported").all()


def test_protocol_capability_audit_uses_positional_indices() -> None:
    dataset = make_synthetic_dataset()
    dataset.obs.index = [f"row-{i}" for i in range(len(dataset.obs))]
    results = audit_protocol_matrix(dataset, seed=0)
    assert len(results) > 0
    assert results["split_id"].ne("").any()
