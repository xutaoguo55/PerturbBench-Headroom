"""Dataset registry, provenance checks, and adapter protocols."""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Protocol

import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset


class RegistryError(ValueError):
    """Raised when registry metadata is incomplete or unsafe to use."""


@dataclass(frozen=True)
class DatasetManifest:
    name: str
    version: str
    source_url: str
    accession: str
    license: str
    sha256: str
    species: str
    gene_id_version: str
    raw_filename: str = "dataset.h5ad"
    platform: str = "unknown"
    tissue: str = "unknown"
    disease: str = "unknown"
    perturbation_type: str = "unknown"
    control_definition: str = "unspecified"
    dose_field: str = "dose"
    time_field: str = "time"
    perturbation_field: str = "perturbation"
    perturbation_family_field: str = "perturbation_family"
    qc_rules: tuple[str, ...] = field(default_factory=tuple)
    usage_restrictions: str = "none declared"
    study_field: str = "study"
    laboratory_field: str = "laboratory"
    donor_field: str = "donor"
    cell_type_field: str = "cell_type"
    batch_field: str = "batch"
    replicate_field: str = "replicate"
    notes: str = ""
    expected_size_bytes: int | None = None
    compression: str = "none"
    source_sha256: str | None = None
    source_size_bytes: int | None = None
    train_validation_test_fields: tuple[str, ...] = field(default_factory=tuple)

    def validate(self) -> None:
        required = (
            "name",
            "version",
            "source_url",
            "accession",
            "license",
            "sha256",
            "species",
            "gene_id_version",
        )
        missing = [field_name for field_name in required if not getattr(self, field_name)]
        if missing:
            raise RegistryError(f"manifest missing required values: {', '.join(missing)}")
        is_hex = all(char in "0123456789abcdef" for char in self.sha256.lower())
        if len(self.sha256) != 64 or not is_hex:
            raise RegistryError("sha256 must be a 64-character hexadecimal checksum")
        if self.expected_size_bytes is not None and self.expected_size_bytes > 50 * 1024**3:
            raise RegistryError("dataset exceeds 50 GiB approval boundary")
        if self.expected_size_bytes is not None and self.expected_size_bytes <= 0:
            raise RegistryError("expected_size_bytes must be positive")
        if self.compression not in {"none", "gzip"}:
            raise RegistryError("compression must be none or gzip")
        if self.source_sha256 is not None:
            source_hex = all(char in "0123456789abcdef" for char in self.source_sha256.lower())
            if len(self.source_sha256) != 64 or not source_hex:
                raise RegistryError("source_sha256 must be a 64-character hexadecimal checksum")
        if self.source_size_bytes is not None and self.source_size_bytes <= 0:
            raise RegistryError("source_size_bytes must be positive")
        if Path(self.raw_filename).name != self.raw_filename:
            raise RegistryError("raw_filename must be a filename without directories")
        if self.source_url.startswith("http://"):
            raise RegistryError("external dataset source_url must use HTTPS")

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)


class DatasetAdapter(Protocol):
    """Adapters must emit the canonical contract and retain source provenance."""

    def load(self, manifest: DatasetManifest) -> PerturbationDataset: ...


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_cached_file(path: Path, manifest: DatasetManifest) -> None:
    manifest.validate()
    if not path.exists():
        raise RegistryError(f"cached file does not exist: {path}")
    observed = sha256_file(path)
    if observed != manifest.sha256:
        raise RegistryError(
            f"checksum mismatch for {path.name}: expected {manifest.sha256}, got {observed}"
        )


def cache_local_file(source: Path, destination: Path, manifest: DatasetManifest) -> Path:
    """Atomically cache a pre-approved local file and verify it before promotion."""
    manifest.validate()
    if (
        manifest.expected_size_bytes is not None
        and source.stat().st_size > manifest.expected_size_bytes
    ):
        raise RegistryError("source exceeds registered size")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".partial")
    shutil.copyfile(source, temporary)
    try:
        validate_cached_file(temporary, manifest)
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return destination


def register_manifest(path: Path, manifest: DatasetManifest) -> None:
    manifest.validate()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(manifest.to_json() + "\n", encoding="utf-8")


def load_manifest(path: Path) -> DatasetManifest:
    raw = json.loads(path.read_text(encoding="utf-8"))
    for tuple_field in ("train_validation_test_fields", "qc_rules"):
        if isinstance(raw.get(tuple_field), list):
            raw[tuple_field] = tuple(raw[tuple_field])
    manifest = DatasetManifest(**raw)
    manifest.validate()
    return manifest


def load_registry(directory: Path) -> dict[str, DatasetManifest]:
    """Load every JSON manifest and reject ambiguous dataset/version identifiers."""
    if not directory.is_dir():
        raise RegistryError(f"registry directory does not exist: {directory}")
    manifests: dict[str, DatasetManifest] = {}
    for path in sorted(directory.glob("*.json")):
        manifest = load_manifest(path)
        key = f"{manifest.name}@{manifest.version}"
        if key in manifests:
            raise RegistryError(f"duplicate registry identifier: {key}")
        manifests[key] = manifest
    if not manifests:
        raise RegistryError(f"registry contains no JSON manifests: {directory}")
    return manifests


def download_registered_file(
    manifest: DatasetManifest,
    cache_directory: Path,
    *,
    timeout_seconds: float = 60.0,
) -> Path:
    """Resume an approved HTTPS download and promote it only after SHA-256 verification."""
    manifest.validate()
    destination = cache_directory / manifest.name / manifest.version / manifest.raw_filename
    if destination.exists():
        validate_cached_file(destination, manifest)
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    source_partial = destination.with_suffix(destination.suffix + ".source.partial")
    partial = destination.with_suffix(destination.suffix + ".partial")
    download_target = source_partial if manifest.compression == "gzip" else partial
    offset = download_target.stat().st_size if download_target.exists() else 0
    headers = {"Range": f"bytes={offset}-"} if offset else {}
    request = urllib.request.Request(manifest.source_url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            status = getattr(response, "status", 200)
            append = offset > 0 and status == 206
            mode = "ab" if append else "wb"
            with download_target.open(mode) as handle:
                shutil.copyfileobj(response, handle, length=1024 * 1024)
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        message = f"download failed; resumable partial retained at {download_target}: {error}"
        raise RegistryError(message) from error
    observed_size = download_target.stat().st_size
    expected_download_size = (
        manifest.source_size_bytes
        if manifest.compression == "gzip"
        else manifest.expected_size_bytes
    )
    if expected_download_size is not None and observed_size != expected_download_size:
        raise RegistryError(
            "downloaded size does not match registered source size; partial retained for audit"
        )
    if manifest.compression == "gzip":
        if (
            manifest.source_sha256 is not None
            and sha256_file(source_partial) != manifest.source_sha256
        ):
            source_partial.unlink(missing_ok=True)
            raise RegistryError("compressed source checksum mismatch")
        try:
            with gzip.open(source_partial, "rb") as source, partial.open("wb") as target:
                shutil.copyfileobj(source, target, length=1024 * 1024)
        except (OSError, EOFError) as error:
            raise RegistryError(
                f"gzip decompression failed; source retained at {source_partial}"
            ) from error
    try:
        validate_cached_file(partial, manifest)
    except RegistryError:
        partial.unlink(missing_ok=True)
        raise
    partial.replace(destination)
    source_partial.unlink(missing_ok=True)
    return destination


def report_unmapped_genes(genes: pd.DataFrame, mapping: dict[str, str]) -> pd.DataFrame:
    """Return unmapped identifiers; mapping never silently drops genes."""
    if "gene_id" not in genes.columns:
        raise RegistryError("gene table must include gene_id")
    result = genes.loc[~genes["gene_id"].isin(mapping)].copy()
    result["mapping_status"] = "unmapped"
    return result
