import gzip
import hashlib
import io
import urllib.request
from pathlib import Path

import pandas as pd
import pytest

from perturbshift_uq.data import (
    DatasetManifest,
    RegistryError,
    cache_local_file,
    download_registered_file,
    load_registry,
    register_manifest,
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


def test_registry_loads_versioned_manifests(tmp_path: Path) -> None:
    registry = tmp_path / "registry"
    register_manifest(registry / "fixture.json", manifest_for(b"small fixture"))
    loaded = load_registry(registry)
    assert list(loaded) == ["unit-test@1"]


def test_registered_download_is_verified_and_resumable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    content = b"registered public fixture"
    original = manifest_for(content)
    manifest = DatasetManifest(
        **{
            **original.__dict__,
            "raw_filename": "fixture.h5ad",
            "expected_size_bytes": len(content),
        }
    )

    class Response(io.BytesIO):
        status = 206

        def __enter__(self) -> "Response":
            return self

        def __exit__(self, *args: object) -> None:
            self.close()

    partial = tmp_path / "cache" / "unit-test" / "1" / "fixture.h5ad.partial"
    partial.parent.mkdir(parents=True)
    partial.write_bytes(content[:8])

    def fake_urlopen(request: urllib.request.Request, timeout: float) -> Response:
        assert request.headers["Range"] == "bytes=8-"
        assert timeout == 60.0
        return Response(content[8:])

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    path = download_registered_file(manifest, tmp_path / "cache")
    assert path.read_bytes() == content


def test_registered_gzip_download_verifies_source_and_decompressed_payload(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    content = b"compressed registered fixture"
    compressed = gzip.compress(content)
    original = manifest_for(content)
    manifest = DatasetManifest(
        **{
            **original.__dict__,
            "raw_filename": "fixture.h5ad",
            "expected_size_bytes": len(content),
            "compression": "gzip",
            "source_sha256": hashlib.sha256(compressed).hexdigest(),
            "source_size_bytes": len(compressed),
        }
    )

    class Response(io.BytesIO):
        status = 200

        def __enter__(self) -> "Response":
            return self

        def __exit__(self, *args: object) -> None:
            self.close()

    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout: Response(compressed))
    path = download_registered_file(manifest, tmp_path / "cache")
    assert path.read_bytes() == content
    assert not path.with_suffix(".h5ad.source.partial").exists()
