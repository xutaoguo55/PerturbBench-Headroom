import json
from pathlib import Path

import pandas as pd

from perturbshift_uq.reporting import aggregate_benchmark_runs, null_dominance_table


def test_aggregate_benchmark_runs_writes_canonical_outputs(tmp_path: Path) -> None:
    run = tmp_path / "run"
    run.mkdir()
    manifest = {"run_id": "run-1", "dataset_id": "dataset", "seed": 0}
    (run / "benchmark_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    pd.DataFrame(
        {
            "unit_id": ["u", "u"],
            "model": ["no_change", "context_residual"],
            "rmse": [1.0, 1.2],
        }
    ).to_csv(run / "benchmark_results.csv", index=False)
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
    assert (output / "null_dominance_results.csv").exists()
    assert "exploratory" in (output / "benchmark_report.md").read_text(encoding="utf-8")


def test_aggregate_benchmark_runs_writes_unit_macro_summary(tmp_path: Path) -> None:
    run = tmp_path / "run"
    run.mkdir()
    manifest = {"run_id": "run-1", "dataset_id": "dataset", "seed": 0}
    (run / "benchmark_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    pd.DataFrame(
        {
            "model": ["no_change", "context_residual", "no_change", "context_residual"],
            "study": ["s1", "s1", "s1", "s1"],
            "context": ["c1", "c1", "c1", "c1"],
            "perturbation": ["p1", "p1", "p1", "p1"],
            "unit_id": ["u1", "u1", "u2", "u2"],
            "rmse": [2.0, 1.0, 2.0, 3.0],
        }
    ).to_csv(run / "benchmark_results.csv", index=False)
    pd.DataFrame({"nominal_coverage": [0.9], "coverage_error": [0.02]}).to_csv(
        run / "calibration_results.csv", index=False
    )
    pd.DataFrame({"reference": ["no_change"], "point_difference": [0.2]}).to_csv(
        run / "ablation_results.csv", index=False
    )
    pd.DataFrame({"unit_id": ["u"], "rmse": [3.0]}).to_csv(
        run / "failure_cases.csv", index=False
    )
    pd.DataFrame({"coverage": [1.0], "selective_risk": [2.0]}).to_csv(
        run / "selective_risk.csv", index=False
    )
    output = tmp_path / "aggregate"
    aggregate_benchmark_runs([run], output)
    macro = pd.read_csv(output / "benchmark_macro_summary.csv")
    assert macro.loc[0, "rmse_mean"] == 2.0
    assert macro.loc[0, "n_units"] == 2


def test_aggregate_benchmark_report_keeps_dataset_seed_units(tmp_path: Path) -> None:
    run_dirs = []
    for dataset_id, rmse in (("d1", 1.0), ("d2", 3.0)):
        run = tmp_path / dataset_id
        run.mkdir()
        manifest = {"run_id": f"{dataset_id}-run", "dataset_id": dataset_id, "seed": 0}
        (run / "benchmark_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        pd.DataFrame(
            {
                "model": ["no_change", "context_residual"],
                "unit_id": [f"{dataset_id}-u", f"{dataset_id}-u"],
                "rmse": [rmse, rmse + 0.5],
            }
        ).to_csv(run / "benchmark_results.csv", index=False)
        pd.DataFrame({"nominal_coverage": [0.9], "coverage_error": [0.02]}).to_csv(
            run / "calibration_results.csv", index=False
        )
        pd.DataFrame({"reference": ["no_change"], "point_difference": [0.2]}).to_csv(
            run / "ablation_results.csv", index=False
        )
        pd.DataFrame({"unit_id": ["u"], "rmse": [rmse]}).to_csv(
            run / "failure_cases.csv", index=False
        )
        pd.DataFrame({"coverage": [1.0], "selective_risk": [rmse]}).to_csv(
            run / "selective_risk.csv", index=False
        )
        run_dirs.append(run)

    output = tmp_path / "aggregate"
    aggregate_benchmark_runs(run_dirs, output)

    report = (output / "benchmark_report.md").read_text(encoding="utf-8")
    assert "| context_residual | 2.500000 | 1.414214 |       2 |" in report
    assert "| no_change        | 2.000000 | 1.414214 |       2 |" in report
    assert "## RMSE By Dataset" in report
    assert "d1" in report and "d2" in report


def test_null_dominance_table_quantifies_headroom() -> None:
    metrics = pd.DataFrame(
        {
            "dataset_id": ["d", "d", "d", "d"],
            "seed": [0, 0, 0, 0],
            "unit_id": ["u1", "u1", "u2", "u2"],
            "model": ["no_change", "context_residual", "no_change", "context_residual"],
            "rmse": [1.0, 1.5, 2.0, 1.0],
        }
    )

    dominance = null_dominance_table(metrics)

    assert dominance["null_is_oracle_best"].tolist() == [True, False]
    assert dominance["best_model"].tolist() == ["context_residual", "context_residual"]
    assert dominance["context_residual_delta_vs_null"].tolist() == [0.5, -1.0]
