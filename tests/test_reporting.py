import json
from pathlib import Path

import pandas as pd

from perturbshift_uq.reporting import aggregate_benchmark_runs


def test_aggregate_benchmark_runs_writes_canonical_outputs(tmp_path: Path) -> None:
    run = tmp_path / "run"
    run.mkdir()
    manifest = {"run_id": "run-1", "dataset_id": "dataset", "seed": 0}
    (run / "benchmark_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    pd.DataFrame({"model": ["no_change", "context_residual"], "rmse": [1.0, 1.2]}).to_csv(
        run / "benchmark_results.csv", index=False
    )
    pd.DataFrame({"nominal_coverage": [0.9], "coverage_error": [0.02]}).to_csv(
        run / "calibration_results.csv", index=False
    )
    pd.DataFrame({"reference": ["no_change"], "point_difference": [0.2]}).to_csv(
        run / "ablation_results.csv", index=False
    )
    pd.DataFrame({"unit_id": ["u"], "rmse": [1.2]}).to_csv(
        run / "failure_cases.csv", index=False
    )
    pd.DataFrame({"coverage": [1.0], "selective_risk": [1.2]}).to_csv(
        run / "selective_risk.csv", index=False
    )
    output = tmp_path / "aggregate"
    aggregate_benchmark_runs([run], output)
    assert (output / "benchmark_results.csv").exists()
    assert (output / "calibration_results.csv").exists()
    assert (output / "failure_cases.csv").exists()
    assert "exploratory" in (output / "benchmark_report.md").read_text(encoding="utf-8")
