import hashlib
from pathlib import Path

import pandas as pd
import pytest

from perturbshift_uq.data import (
    DatasetManifest,
    RegistryError,
    cache_local_file,
    report_unmapped_genes,
)


def manifest_for(content: bytes) -> DatasetManifest:
    return DatasetManifest(
        name="unit-test",
        version="1",
        source_url="https://example.invalid/data",
        accession="TEST1",
        license="CC-BY-4.0",
        sha256=hashlib.sha256(content).hexdigest(),
        species="human",
        gene_id_version="ensembl-109",
    )


def test_atomic_local_cache_and_checksum(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_bytes(b"small fixture")
    destination = tmp_path / "cache" / "data.txt"
    assert cache_local_file(source, destination, manifest_for(b"small fixture")) == destination
    assert destination.read_bytes() == b"small fixture"
    with pytest.raises(RegistryError, match="checksum"):
        cache_local_file(source, tmp_path / "bad.txt", manifest_for(b"different"))


def test_unmapped_genes_are_reported() -> None:
    result = report_unmapped_genes(pd.DataFrame({"gene_id": ["A", "B"]}), {"A": "A1"})
    assert result["gene_id"].tolist() == ["B"]
    assert result["mapping_status"].tolist() == ["unmapped"]
