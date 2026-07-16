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


def test_anndata_adapter_supports_audited_constants_and_bounded_subset(tmp_path: Path) -> None:
    ad = pytest.importorskip("anndata")
    import numpy as np
    import pandas as pd

    path = tmp_path / "bounded.h5ad"
    ad.AnnData(
        X=np.arange(30, dtype=float).reshape(6, 5),
        obs=pd.DataFrame(
            {
                "pert": ["control", "control", "P1", "P1", "drop", "drop"],
                "rep": ["r1", "r2", "r1", "r2", "r1", "r2"],
                "type": ["K562"] * 6,
                "library": [100.0] * 6,
            },
            index=[f"cell-{index}" for index in range(6)],
        ),
    ).write_h5ad(path)
    manifest = DatasetManifest(
        name="bounded",
        version="1",
        source_url="https://example.invalid/bounded.h5ad",
        accession="TEST-BOUNDED",
        license="CC-BY-4.0",
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        species="human",
        gene_id_version="symbols-as-reported",
    )
    fields = AnnDataFieldMap(
        "__index__",
        "unused",
        "unused",
        "unused",
        "unused",
        "type",
        "unused",
        "pert",
        "unused",
        "unused",
        "unused",
        "rep",
        ("control",),
    )
    constants = {
        "study": "study-not-reported",
        "laboratory": "laboratory-not-reported",
        "donor": "donor-not-reported",
        "batch": "batch-not-reported",
        "context": "K562",
        "perturbation_family": "CRISPRi",
        "dose": "not-reported",
        "time": "not-reported",
    }
    output = AnnDataAdapter(
        fields,
        constant_fields=constants,
        included_perturbations=("control", "P1", "drop"),
        excluded_perturbations=("drop",),
        max_cells_per_perturbation_replicate=1,
        max_genes=3,
        library_size_field="library",
        target_sum=100.0,
        log1p=True,
        replicate_with_perturbation=True,
        seed=2,
    ).load(path, manifest)
    assert output.expression.shape == (4, 3)
    assert set(output.obs["perturbation"]) == {"control", "P1"}
    assert set(output.obs["donor"]) == {"donor-not-reported"}
    assert output.obs["replicate"].str.contains("::", regex=False).all()
    assert np.all(output.expression >= 0)


def test_anndata_adapter_filters_nonpositive_library_sizes(tmp_path: Path) -> None:
    ad = pytest.importorskip("anndata")
    import numpy as np
    import pandas as pd

    path = tmp_path / "qc.h5ad"
    ad.AnnData(
        X=np.array([[0.0, 0.0], [2.0, 1.0], [3.0, 2.0]]),
        obs=pd.DataFrame(
            {
                "pert": ["control", "control", "P1"],
                "rep": ["r0", "r1", "r0"],
                "type": ["K562"] * 3,
                "library": [0.0, 3.0, 5.0],
            }
        ),
    ).write_h5ad(path)
    manifest = DatasetManifest(
        name="qc",
        version="1",
        source_url="https://example.invalid/qc.h5ad",
        accession="TEST-QC",
        license="CC-BY-4.0",
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        species="human",
        gene_id_version="symbols-as-reported",
    )
    fields = AnnDataFieldMap(
        "__index__", "unused", "unused", "unused", "unused", "type", "unused",
        "pert", "unused", "unused", "unused", "rep", ("control",),
    )
    output = AnnDataAdapter(
        fields,
        constant_fields={
            "study": "s", "laboratory": "l", "donor": "d", "batch": "b",
            "context": "ctx", "perturbation_family": "family", "dose": "0", "time": "24",
        },
        library_size_field="library",
        min_library_size=1.0,
    ).load(path, manifest)
    assert output.n_cells == 2
    assert output.obs["perturbation"].tolist() == ["control", "P1"]


def test_anndata_adapter_selects_explicit_gene_ids_in_order(tmp_path: Path) -> None:
    ad = pytest.importorskip("anndata")
    import numpy as np
    import pandas as pd

    path = tmp_path / "genes.h5ad"
    adata = ad.AnnData(
        X=np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]),
        obs=pd.DataFrame(
            {
                "pert": ["control", "P1"],
                "rep": ["r0", "r1"],
                "type": ["K562", "K562"],
            },
            index=["c0", "c1"],
        ),
    )
    adata.var_names = ["gene_b", "gene_a", "gene_c"]
    adata.write_h5ad(path)
    manifest = DatasetManifest(
        name="ordered-genes",
        version="1",
        source_url="https://example.invalid/genes.h5ad",
        accession="TEST-GENES",
        license="CC-BY-4.0",
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        species="human",
        gene_id_version="symbols-as-reported",
    )
    fields = AnnDataFieldMap(
        "__index__",
        "unused",
        "unused",
        "unused",
        "unused",
        "type",
        "unused",
        "pert",
        "unused",
        "unused",
        "unused",
        "rep",
        ("control",),
    )
    output = AnnDataAdapter(
        fields,
        constant_fields={
            "study": "s",
            "laboratory": "l",
            "donor": "d",
            "batch": "b",
            "context": "K562",
            "perturbation_family": "CRISPRi",
            "dose": "not-reported",
            "time": "not-reported",
        },
        gene_ids=("gene_c", "gene_a"),
    ).load(path, manifest)
    assert output.genes["gene_id"].tolist() == ["gene_c", "gene_a"]
    assert output.expression.tolist() == [[3.0, 2.0], [6.0, 5.0]]
