import hashlib
from pathlib import Path

import pytest

from perturbshift_uq.adapters import AnnDataAdapter, AnnDataFieldMap
from perturbshift_uq.data import DatasetManifest


def test_anndata_adapter_requires_checksum_and_maps_fields(tmp_path: Path) -> None:
    ad = pytest.importorskip("anndata")
    import numpy as np
    import pandas as pd

    path = tmp_path / "fixture.h5ad"
    ad.AnnData(
        X=np.array([[1.0, 2.0], [2.0, 1.0]]),
        obs=pd.DataFrame(
            {
                "cid": ["c1", "c2"],
                "study_raw": ["s", "s"],
                "lab": ["l", "l"],
                "donor_raw": ["d", "d"],
                "batch_raw": ["b", "b"],
                "type": ["t", "t"],
                "ctx": ["ctx", "ctx"],
                "pert": ["control", "P1"],
                "family": ["none", "f"],
                "dose_raw": ["0", "1"],
                "time_raw": ["24", "24"],
                "rep": ["r0", "r1"],
            },
            index=["x", "y"],
        ),
    ).write_h5ad(path)
    manifest = DatasetManifest(
        name="real-smoke",
        version="1",
        source_url="https://example.invalid",
        accession="TEST",
        license="CC-BY-4.0",
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        species="human",
        gene_id_version="unknown",
    )
    fields = AnnDataFieldMap(
        "cid",
        "study_raw",
        "lab",
        "donor_raw",
        "batch_raw",
        "type",
        "ctx",
        "pert",
        "family",
        "dose_raw",
        "time_raw",
        "rep",
        ("control",),
    )
    output = AnnDataAdapter(fields).load(path, manifest)
    assert output.n_cells == 2
    assert output.obs["is_control"].tolist() == [True, False]
