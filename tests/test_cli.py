import json
from pathlib import Path

import pandas as pd
import pytest
from test_data import manifest_for
from typer import BadParameter
from typer.testing import CliRunner

from perturbshift_uq.cli import _validate_delta_control_support, app
from perturbshift_uq.data import register_manifest
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.splits import ContextMode, Protocol


def test_synthetic_cpu_smoke_cli_writes_artifacts(tmp_path: Path) -> None:
    config = Path(__file__).parents[1] / "configs" / "synthetic_smoke.json"
    result = CliRunner().invoke(
        app, ["smoke", "--output-dir", str(tmp_path), "--config", str(config)]
    )
    assert result.exit_code == 0, result.stdout
    assert (tmp_path / "benchmark_results.csv").exists()
    assert (tmp_path / "benchmark_manifest.json").exists()
    assert (tmp_path / "calibration_results.csv").exists()
    assert (tmp_path / "ablation_results.csv").exists()
    assert (tmp_path / "failure_cases.csv").exists()
    assert (tmp_path / "selective_risk.csv").exists()
    calibration = pd.read_csv(tmp_path / "calibration_results.csv")
    assert calibration["nominal_coverage"].tolist() == [0.8, 0.9, 0.95]
    manifest = json.loads((tmp_path / "benchmark_manifest.json").read_text())
    assert manifest["configuration"]["model_rank"] == 2
    assert manifest["configuration"]["ensemble_size"] == 3


def test_synthetic_cpu_smoke_cli_accepts_grn_prior(tmp_path: Path) -> None:
    config = Path(__file__).parents[1] / "configs" / "synthetic_grn_smoke.json"
    result = CliRunner().invoke(
        app, ["smoke", "--output-dir", str(tmp_path), "--config", str(config)]
    )
    assert result.exit_code == 0, result.stdout
    assert (tmp_path / "benchmark_results.csv").exists()


def test_dataset_validate_command(tmp_path: Path) -> None:
    registry = tmp_path / "registry"
    register_manifest(registry / "fixture.json", manifest_for(b"fixture"))
    result = CliRunner().invoke(
        app, ["dataset", "validate", "--registry-dir", str(registry)]
    )
    assert result.exit_code == 0
    assert "validated 1 dataset manifest" in result.stdout


def test_split_audit_cli_writes_protocol_matrix(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["split-audit", "--output-dir", str(tmp_path)])
    assert result.exit_code == 0, result.stdout
    audit = pd.read_csv(tmp_path / "split_audit.csv")
    assert len(audit) == len(Protocol) * len(ContextMode)
    assert set(audit["context_mode"]) == {"context-available", "context-unavailable"}
    assert (tmp_path / "split_audit.json").exists()
    rows = json.loads((tmp_path / "split_audit.json").read_text())
    assert len(rows) == len(Protocol) * len(ContextMode)
    assert all(row["audit_checks"] for row in rows)
    manifest = json.loads((tmp_path / "split_audit_manifest.json").read_text())
    assert manifest["n_rows"] == len(Protocol) * len(ContextMode)
    assert manifest["n_protocols"] == len(Protocol)


def test_real_ood_preflight_rejects_training_context_without_permitted_control() -> None:
    dataset = make_synthetic_dataset()
    perturbed = dataset.obs.index[
        (dataset.obs["context"] == "S1|D1|T") & (dataset.obs["perturbation"] == "P1")
    ].to_numpy()
    controls = dataset.obs.index[
        dataset.obs["is_control"] & (dataset.obs["context"] != "S1|D1|T")
    ].to_numpy()
    with pytest.raises(BadParameter, match="refusing to use evaluation controls"):
        _validate_delta_control_support(dataset, perturbed, controls, "training")


def test_container_inputs_exist() -> None:
    root = Path(__file__).parents[1]
    dockerfile = (root / "Dockerfile").read_text(encoding="utf-8")
    for source in ("pyproject.toml", "README.md", "requirements.lock", "docs/MODEL_CARD.md"):
        assert (root / source).exists()
    assert "FROM python:3.9-slim" in dockerfile
    assert "pip install --no-cache-dir -r requirements.lock" in dockerfile
    assert "pip install --no-cache-dir --no-deps ." in dockerfile
    assert "COPY docs/MODEL_CARD.md ./MODEL_CARD.md" in dockerfile
