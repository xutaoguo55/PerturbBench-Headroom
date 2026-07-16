from pathlib import Path

from typer.testing import CliRunner

from perturbshift_uq.cli import app


def test_synthetic_cpu_smoke_cli_writes_artifacts(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["smoke", "--output-dir", str(tmp_path)])
    assert result.exit_code == 0, result.stdout
    assert (tmp_path / "benchmark_results.csv").exists()
    assert (tmp_path / "benchmark_manifest.json").exists()
