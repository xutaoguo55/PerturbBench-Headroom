"""Unit tests for the PGAA bridge module."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.pgaa_bridge import (
    PGAA_AVAILABLE,
    PGAABridgeError,
    aggregate_unit_headroom,
    default_perturbation_to_target,
    extract_pgaa_inputs,
    run_pgaa,
    run_pgaa_for_dataset_perturbation,
    summarize_pgaa_by_gene,
)


def test_extract_pgaa_inputs_basic() -> None:
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=4)
    inputs = extract_pgaa_inputs(dataset, "P1", target_gene="GENE1")
    assert inputs.target_gene == "GENE1"
    assert inputs.perturbation == "P1"
    assert len(inputs.perturbed_idx) == 24  # 3 contexts * 2 replicates * 4 cells
    assert len(inputs.control_idx) == 24
    assert inputs.expression.shape[1] == 6
    assert set(inputs.metadata["group"]) == {"perturbed", "control"}


def test_default_perturbation_to_target() -> None:
    assert default_perturbation_to_target("CEBPE") == "CEBPE"
    assert default_perturbation_to_target("RRP8_+_6624578.23-P1P2") == "RRP8"
    assert default_perturbation_to_target("MYC-A") == "MYC"
    assert default_perturbation_to_target("control") is None
    assert default_perturbation_to_target("non-targeting") is None


def test_extract_pgaa_inputs_missing_target() -> None:
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=4)
    with pytest.raises(PGAABridgeError, match="not in dataset genes"):
        extract_pgaa_inputs(dataset, "P1", target_gene="NOT_A_GENE")


def test_headroom_metadata_is_stable_without_pgaa() -> None:
    """Labels must remain textual and reproducible across Python processes."""
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=4)
    inputs = extract_pgaa_inputs(dataset, "P1", target_gene="GENE1")
    from perturbshift_uq.pgaa_bridge import PGAAResult, aggregate_unit_headroom

    result = PGAAResult(
        target_gene=inputs.target_gene,
        perturbation=inputs.perturbation,
        s1=pd.DataFrame(
            {"gene": ["GENE1"], "W_std_observed": [1.0], "z_score": [1.0], "p_value_perm": [0.5]}
        ),
        s2=None,
    )
    summary = aggregate_unit_headroom(result)
    assert summary["target_gene"] == "GENE1"


@pytest.mark.skipif(not PGAA_AVAILABLE, reason="PGAA not installed")
def test_run_pgaa_smoke() -> None:
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=4)
    inputs = extract_pgaa_inputs(dataset, "P1", target_gene="GENE1")
    result = run_pgaa(inputs, run_s1=True, run_s2=True, n_perms_s1=50, n_bins_s2=5)
    assert result.s1 is not None
    assert result.s2 is not None
    assert "gene" in result.s1.columns
    assert "z_score" in result.s1.columns
    assert "gene" in result.s2.columns
    assert "S2" in result.s2.columns


@pytest.mark.skipif(not PGAA_AVAILABLE, reason="PGAA not installed")
def test_summarize_pgaa_by_gene() -> None:
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=4)
    result = run_pgaa_for_dataset_perturbation(
        dataset,
        "P1",
        target_gene="GENE1",
        run_s1=True,
        run_s2=True,
        n_perms_s1=50,
        n_bins_s2=5,
    )
    merged = summarize_pgaa_by_gene(result)
    assert "gene" in merged.columns
    assert "z_score" in merged.columns
    assert "S2" in merged.columns


@pytest.mark.skipif(not PGAA_AVAILABLE, reason="PGAA not installed")
def test_aggregate_unit_headroom() -> None:
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=4)
    result = run_pgaa_for_dataset_perturbation(
        dataset,
        "P1",
        target_gene="GENE1",
        run_s1=True,
        run_s2=True,
        n_perms_s1=50,
        n_bins_s2=5,
    )
    summary = aggregate_unit_headroom(result, top_k=3)
    assert "headroom_score" in summary
    assert "n_tested_genes" in summary
    assert not np.isnan(summary["headroom_score"])
    assert summary["n_tested_genes"] == 5.0


def test_pgaa_not_available_error(monkeypatch) -> None:
    monkeypatch.setattr("perturbshift_uq.pgaa_bridge.PGAA_AVAILABLE", False)
    from perturbshift_uq.pgaa_bridge import _require_pgaa

    with pytest.raises(PGAABridgeError, match="PGAA is not importable"):
        _require_pgaa()
