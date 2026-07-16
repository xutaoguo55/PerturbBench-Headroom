"""Strict small JSON configuration loader for reproducible CLI runs."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


@dataclass(frozen=True)
class SyntheticSmokeConfig:
    dataset_seed: int = 7
    split_seed: int = 0
    held_out_study: str = "S2"
    context_mode: str = "context-available"
    nominal_coverage: float = 0.9
    model_rank: int = 2
    ensemble_size: int = 3
    backend: str = "sklearn"
    torch_epochs: int = 100
    torch_learning_rate: float = 1e-2
    torch_batch_size: int = 32
    device: str = "auto"
    grn_prior_path: Optional[str] = None
    grn_prior_source: str = ""
    grn_strength: float = 0.0

    def validate(self) -> None:
        if self.context_mode not in {"context-available", "context-unavailable"}:
            raise ValueError("context_mode must be context-available or context-unavailable")
        if not 0 < self.nominal_coverage < 1:
            raise ValueError("nominal_coverage must be between zero and one")
        if self.model_rank <= 0 or self.ensemble_size <= 0:
            raise ValueError("model_rank and ensemble_size must be positive")
        if self.backend not in {"sklearn", "torch"}:
            raise ValueError("backend must be sklearn or torch")
        if self.torch_epochs <= 0 or self.torch_learning_rate <= 0 or self.torch_batch_size <= 0:
            raise ValueError("torch training settings must be positive")
        if self.device not in {"auto", "cpu", "cuda", "mps"}:
            raise ValueError("device must be auto, cpu, cuda, or mps")
        if not 0 <= self.grn_strength <= 1:
            raise ValueError("grn_strength must be between zero and one")
        if self.grn_prior_path is None and self.grn_strength:
            raise ValueError("grn_strength requires grn_prior_path")
        if self.grn_prior_path is not None and not self.grn_prior_source:
            raise ValueError("grn_prior_source is required when grn_prior_path is set")


def load_synthetic_smoke_config(path: Path | None) -> SyntheticSmokeConfig:
    if path is None:
        config = SyntheticSmokeConfig()
    else:
        config = SyntheticSmokeConfig(**json.loads(path.read_text(encoding="utf-8")))
    config.validate()
    return config


@dataclass(frozen=True)
class AnnDataSmokeConfig:
    manifest_path: str
    cache_path: str
    held_out_perturbation: str
    included_perturbations: tuple[str, ...]
    control_values: tuple[str, ...]
    fields: dict[str, str]
    constant_fields: dict[str, str]
    excluded_perturbations: tuple[str, ...] = ()
    max_cells_per_perturbation_replicate: int = 100
    max_genes: int = 512
    library_size_field: Optional[str] = None
    min_library_size: Optional[float] = None
    target_sum: float = 10_000.0
    log1p: bool = True
    replicate_with_perturbation: bool = True
    split_seed: int = 0
    nominal_coverage: float = 0.9
    model_rank: int = 2
    ensemble_size: int = 3
    backend: str = "sklearn"
    torch_epochs: int = 100
    torch_learning_rate: float = 1e-2
    torch_batch_size: int = 32
    device: str = "auto"
    grn_prior_path: Optional[str] = None
    grn_prior_source: str = ""
    grn_strength: float = 0.0

    def validate(self) -> None:
        required_fields = {
            "cell_id",
            "study",
            "laboratory",
            "donor",
            "batch",
            "cell_type",
            "context",
            "perturbation",
            "perturbation_family",
            "dose",
            "time",
            "replicate",
        }
        if set(self.fields) != required_fields:
            raise ValueError("fields must define exactly the canonical AnnData mappings")
        if self.held_out_perturbation not in self.included_perturbations:
            raise ValueError("held_out_perturbation must be predeclared in included_perturbations")
        if not set(self.control_values).intersection(self.included_perturbations):
            raise ValueError("included_perturbations must contain an explicit control value")
        if self.max_cells_per_perturbation_replicate <= 0 or self.max_genes <= 0:
            raise ValueError("smoke subset limits must be positive")
        if self.min_library_size is not None and self.min_library_size < 0:
            raise ValueError("min_library_size must be non-negative")
        if self.min_library_size is not None and self.library_size_field is None:
            raise ValueError("min_library_size requires library_size_field")
        if not 0 < self.nominal_coverage < 1:
            raise ValueError("nominal_coverage must be between zero and one")
        if self.model_rank <= 0 or self.ensemble_size <= 0:
            raise ValueError("model_rank and ensemble_size must be positive")
        if self.backend not in {"sklearn", "torch"}:
            raise ValueError("backend must be sklearn or torch")
        if self.torch_epochs <= 0 or self.torch_learning_rate <= 0 or self.torch_batch_size <= 0:
            raise ValueError("torch training settings must be positive")
        if self.device not in {"auto", "cpu", "cuda", "mps"}:
            raise ValueError("device must be auto, cpu, cuda, or mps")
        if not 0 <= self.grn_strength <= 1:
            raise ValueError("grn_strength must be between zero and one")
        if self.grn_prior_path is None and self.grn_strength:
            raise ValueError("grn_strength requires grn_prior_path")
        if self.grn_prior_path is not None and not self.grn_prior_source:
            raise ValueError("grn_prior_source is required when grn_prior_path is set")


def load_anndata_smoke_config(path: Path) -> AnnDataSmokeConfig:
    raw: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    for field_name in ("included_perturbations", "control_values", "excluded_perturbations"):
        if isinstance(raw.get(field_name), list):
            raw[field_name] = tuple(raw[field_name])
    config = AnnDataSmokeConfig(**raw)
    config.validate()
    return config
