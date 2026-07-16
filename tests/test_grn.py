from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from perturbshift_uq.grn import GRNError, load_gene_network_prior


def test_gene_network_prior_maps_edges_and_reports_unmapped(tmp_path: Path) -> None:
    path = tmp_path / "edges.csv"
    pd.DataFrame(
        {
            "source": ["G0", "G1", "missing"],
            "target": ["G1", "G2", "G0"],
            "weight": [1.0, 0.5, 1.0],
        }
    ).to_csv(path, index=False)
    prior = load_gene_network_prior(path, ("G0", "G1", "G2"), "unit-test prior")
    assert prior.mapped_edges == 2
    assert prior.unmapped_edges == 1
    values = np.array([[1.0, 0.0, 0.0]])
    smoothed = prior.smooth(values, strength=0.5)
    assert smoothed.shape == values.shape
    assert smoothed[0, 1] > 0


def test_gene_network_prior_rejects_unmapped_only_edges(tmp_path: Path) -> None:
    path = tmp_path / "edges.csv"
    pd.DataFrame({"source": ["X"], "target": ["Y"]}).to_csv(path, index=False)
    with pytest.raises(GRNError, match="no edges mapped"):
        load_gene_network_prior(path, ("G0",), "unit-test prior")
