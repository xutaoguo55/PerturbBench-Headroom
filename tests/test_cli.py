from pathlib import Path

from typer.testing import CliRunner

from perturbshift_uq.cli import app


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
