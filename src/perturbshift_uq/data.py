"""Dataset registry, provenance checks, and adapter protocols."""

from __future__ import annotations

import hashlib
import json
import shutil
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
    study_field: str = "study"
    laboratory_field: str = "laboratory"
    donor_field: str = "donor"
    cell_type_field: str = "cell_type"
    batch_field: str = "batch"
    replicate_field: str = "replicate"
    notes: str = ""
    expected_size_bytes: int | None = None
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
    if isinstance(raw.get("train_validation_test_fields"), list):
        raw["train_validation_test_fields"] = tuple(raw["train_validation_test_fields"])
    manifest = DatasetManifest(**raw)
    manifest.validate()
    return manifest


def report_unmapped_genes(genes: pd.DataFrame, mapping: dict[str, str]) -> pd.DataFrame:
    """Return unmapped identifiers; mapping never silently drops genes."""
    if "gene_id" not in genes.columns:
        raise RegistryError("gene table must include gene_id")
    result = genes.loc[~genes["gene_id"].isin(mapping)].copy()
    result["mapping_status"] = "unmapped"
    return result
