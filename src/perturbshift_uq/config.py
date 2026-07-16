"""Strict small JSON configuration loader for reproducible CLI runs."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SyntheticSmokeConfig:
    dataset_seed: int = 7
    split_seed: int = 0
    held_out_study: str = "S2"
    context_mode: str = "context-available"
    nominal_coverage: float = 0.9

    def validate(self) -> None:
        if self.context_mode not in {"context-available", "context-unavailable"}:
            raise ValueError("context_mode must be context-available or context-unavailable")
        if not 0 < self.nominal_coverage < 1:
            raise ValueError("nominal_coverage must be between zero and one")


def load_synthetic_smoke_config(path: Path | None) -> SyntheticSmokeConfig:
    if path is None:
        config = SyntheticSmokeConfig()
    else:
        config = SyntheticSmokeConfig(**json.loads(path.read_text(encoding="utf-8")))
    config.validate()
    return config
