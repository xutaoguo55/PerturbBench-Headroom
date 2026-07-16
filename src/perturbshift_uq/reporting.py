"""Machine-readable outputs with provenance rather than narrative-only results."""

from __future__ import annotations

import json
import platform
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class RunManifest:
    run_id: str
    dataset_id: str
    dataset_version: str
    dataset_checksum: str
    split_id: str
    seed: int
    configuration: dict[str, object]
    git_revision: str
    software: str = platform.python_version()
    started_at_utc: str = "not-recorded"
    duration_seconds: float = float("nan")
    peak_memory_mb: float = float("nan")
    gpu_info: str = "not-recorded"
    exceptions: tuple[str, ...] = ()
    exclusions: tuple[str, ...] = ()


def current_git_revision(directory: Path) -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=directory, check=False, capture_output=True, text=True
    )
    return result.stdout.strip() if result.returncode == 0 else "UNCOMMITTED"


def write_run_artifacts(
    directory: Path, manifest: RunManifest, metrics: pd.DataFrame, section: str = "benchmark"
) -> tuple[Path, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    metrics_path = directory / f"{section}_results.csv"
    manifest_path = directory / f"{section}_manifest.json"
    metrics.to_csv(metrics_path, index=False)
    manifest_path.write_text(
        json.dumps(asdict(manifest), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metrics_path, manifest_path
