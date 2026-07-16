"""Machine-readable outputs with provenance rather than narrative-only results."""

from __future__ import annotations

import json
import platform
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd


class ReportingError(ValueError):
    """Raised when run artifacts are missing or incompatible."""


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
    if result.returncode != 0:
        return "UNCOMMITTED"
    revision = result.stdout.strip()
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=directory,
        check=False,
        capture_output=True,
        text=True,
    )
    return f"{revision}-dirty" if status.stdout.strip() else revision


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


def null_dominance_table(metrics: pd.DataFrame) -> pd.DataFrame:
    """Compare every model against the no-change null at the same benchmark unit."""
    required = {"dataset_id", "seed", "unit_id", "model", "rmse"}
    if not required.issubset(metrics.columns):
        raise ReportingError(
            "null dominance analysis requires dataset_id, seed, unit_id, model, rmse"
        )
    pivot = metrics.pivot_table(
        index=["dataset_id", "seed", "unit_id"],
        columns="model",
        values="rmse",
        aggfunc="mean",
    )
    if "no_change" not in pivot.columns:
        raise ReportingError("null dominance analysis requires a no_change model")
    non_null_columns = [column for column in pivot.columns if column != "no_change"]
    if not non_null_columns:
        raise ReportingError("null dominance analysis requires at least one non-null model")
    non_null = pivot[non_null_columns]
    rows = pivot.reset_index()
    rows["no_change_rmse"] = pivot["no_change"].to_numpy()
    rows["best_model"] = non_null.idxmin(axis=1).to_numpy()
    rows["best_non_null_rmse"] = non_null.min(axis=1).to_numpy()
    rows["oracle_best_rmse"] = pivot.min(axis=1).to_numpy()
    rows["null_is_oracle_best"] = rows["no_change_rmse"] <= rows["best_non_null_rmse"]
    rows["context_residual_delta_vs_null"] = (
        pivot["context_residual"].to_numpy() - rows["no_change_rmse"].to_numpy()
        if "context_residual" in pivot.columns
        else float("nan")
    )
    rows["null_guarded_delta_vs_null"] = (
        pivot["null_guarded_residual"].to_numpy() - rows["no_change_rmse"].to_numpy()
        if "null_guarded_residual" in pivot.columns
        else float("nan")
    )
    return rows[
        [
            "dataset_id",
            "seed",
            "unit_id",
            "no_change_rmse",
            "best_model",
            "best_non_null_rmse",
            "oracle_best_rmse",
            "null_is_oracle_best",
            "context_residual_delta_vs_null",
            "null_guarded_delta_vs_null",
        ]
    ]


def _headroom_labeled_units(
    null_dominance: pd.DataFrame, minimum_relative_headroom: float
) -> pd.DataFrame:
    required = {
        "dataset_id",
        "no_change_rmse",
        "oracle_best_rmse",
        "null_is_oracle_best",
        "context_residual_delta_vs_null",
        "null_guarded_delta_vs_null",
    }
    if not required.issubset(null_dominance.columns):
        raise ReportingError("headroom strata analysis requires null dominance columns")
    if minimum_relative_headroom < 0:
        raise ReportingError("minimum_relative_headroom must be non-negative")

    rows = null_dominance.copy()
    if "seed" not in rows.columns:
        rows["seed"] = 0
    if "unit_id" not in rows.columns:
        rows["unit_id"] = range(len(rows))
    rows["oracle_headroom_rmse"] = rows["no_change_rmse"] - rows["oracle_best_rmse"]
    rows["oracle_relative_headroom"] = rows["oracle_headroom_rmse"].where(
        rows["no_change_rmse"] == 0, rows["oracle_headroom_rmse"] / rows["no_change_rmse"]
    )
    rows.loc[rows["no_change_rmse"] == 0, "oracle_relative_headroom"] = 0.0
    rows["headroom_stratum"] = "response_headroom"
    rows.loc[rows["null_is_oracle_best"], "headroom_stratum"] = "null_dominated"
    rows.loc[
        (~rows["null_is_oracle_best"])
        & (rows["oracle_relative_headroom"] < minimum_relative_headroom),
        "headroom_stratum",
    ] = "near_null"
    return rows


def headroom_decision_tables(
    metrics: pd.DataFrame, minimum_relative_headroom: float = 0.05
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Score prediction-vs-null decisions under fixed diagnostic headroom strata.

    The score is evaluation-only. Response-headroom units reward relative RMSE
    improvement over no-change. Null-dominated and near-null units do not reward
    tiny gains; they only penalize overreach when a model is worse than no-change.
    """
    required = {"dataset_id", "seed", "unit_id", "model", "rmse"}
    if not required.issubset(metrics.columns):
        raise ReportingError(
            "headroom decision analysis requires dataset_id, seed, unit_id, model, rmse"
        )
    dominance = null_dominance_table(metrics)
    labeled = _headroom_labeled_units(dominance, minimum_relative_headroom)
    rows = metrics[["dataset_id", "seed", "unit_id", "model", "rmse"]].copy()
    rows = rows.merge(
        labeled[
            [
                "dataset_id",
                "seed",
                "unit_id",
                "no_change_rmse",
                "oracle_best_rmse",
                "oracle_headroom_rmse",
                "oracle_relative_headroom",
                "headroom_stratum",
            ]
        ],
        on=["dataset_id", "seed", "unit_id"],
        how="left",
        validate="many_to_one",
    )
    denominator = rows["no_change_rmse"].where(rows["no_change_rmse"] != 0, 1.0)
    rows["relative_delta_vs_null"] = (rows["no_change_rmse"] - rows["rmse"]) / denominator
    rows["overreach_penalty"] = ((rows["rmse"] - rows["no_change_rmse"]) / denominator).clip(
        lower=0.0
    )
    rows["response_gain"] = rows["relative_delta_vs_null"].where(
        rows["headroom_stratum"] == "response_headroom", 0.0
    )
    rows["headroom_aware_utility"] = rows["response_gain"].where(
        rows["headroom_stratum"] == "response_headroom", -rows["overreach_penalty"]
    )
    summary = (
        rows.groupby("model", sort=True)
        .agg(
            mean_headroom_aware_utility=("headroom_aware_utility", "mean"),
            mean_response_gain=("response_gain", "mean"),
            mean_overreach_penalty=("overreach_penalty", "mean"),
            mean_relative_delta_vs_null=("relative_delta_vs_null", "mean"),
            response_headroom_units=(
                "headroom_stratum",
                lambda values: int((values == "response_headroom").sum()),
            ),
            evaluated_units=("headroom_stratum", "size"),
        )
        .reset_index()
    )
    return (
        rows[
            [
                "dataset_id",
                "seed",
                "unit_id",
                "model",
                "headroom_stratum",
                "rmse",
                "no_change_rmse",
                "oracle_best_rmse",
                "oracle_headroom_rmse",
                "oracle_relative_headroom",
                "relative_delta_vs_null",
                "response_gain",
                "overreach_penalty",
                "headroom_aware_utility",
            ]
        ],
        summary,
    )


def headroom_strata_table(
    null_dominance: pd.DataFrame, minimum_relative_headroom: float = 0.05
) -> pd.DataFrame:
    """Summarize whether benchmark units have meaningful oracle headroom over no-change."""
    rows = _headroom_labeled_units(null_dominance, minimum_relative_headroom)
    summary = (
        rows.groupby(["dataset_id", "headroom_stratum"], sort=True)
        .agg(
            n_units=("headroom_stratum", "size"),
            mean_no_change_rmse=("no_change_rmse", "mean"),
            mean_oracle_best_rmse=("oracle_best_rmse", "mean"),
            mean_oracle_headroom_rmse=("oracle_headroom_rmse", "mean"),
            mean_oracle_relative_headroom=("oracle_relative_headroom", "mean"),
            mean_context_residual_delta_vs_null=(
                "context_residual_delta_vs_null",
                "mean",
            ),
            mean_null_guarded_delta_vs_null=("null_guarded_delta_vs_null", "mean"),
        )
        .reset_index()
    )
    dataset_totals = rows.groupby("dataset_id", sort=True).agg(dataset_units=("dataset_id", "size"))
    summary = summary.merge(dataset_totals, on="dataset_id")
    summary["unit_fraction"] = summary["n_units"] / summary["dataset_units"]
    return summary[
        [
            "dataset_id",
            "headroom_stratum",
            "n_units",
            "dataset_units",
            "unit_fraction",
            "mean_no_change_rmse",
            "mean_oracle_best_rmse",
            "mean_oracle_headroom_rmse",
            "mean_oracle_relative_headroom",
            "mean_context_residual_delta_vs_null",
            "mean_null_guarded_delta_vs_null",
        ]
    ]


def aggregate_benchmark_runs(run_directories: list[Path], output_directory: Path) -> None:
    """Aggregate actual run artifacts and generate a compact auditable Markdown report."""
    if not run_directories:
        raise ReportingError("at least one run directory is required")
    tables: dict[str, list[pd.DataFrame]] = {
        "benchmark": [],
        "calibration": [],
        "ablation": [],
        "failure_cases": [],
        "selective_risk": [],
    }
    manifests: list[dict[str, object]] = []
    file_names = {
        "benchmark": "benchmark_results.csv",
        "calibration": "calibration_results.csv",
        "ablation": "ablation_results.csv",
        "failure_cases": "failure_cases.csv",
        "selective_risk": "selective_risk.csv",
    }
    for directory in run_directories:
        manifest_path = directory / "benchmark_manifest.json"
        if not manifest_path.exists():
            raise ReportingError(f"missing run manifest: {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifests.append(manifest)
        for section, file_name in file_names.items():
            path = directory / file_name
            if not path.exists():
                raise ReportingError(f"missing {section} artifact: {path}")
            table = pd.read_csv(path)
            table.insert(0, "seed", manifest["seed"])
            table.insert(0, "run_id", manifest["run_id"])
            table.insert(0, "dataset_id", manifest["dataset_id"])
            tables[section].append(table)
    output_directory.mkdir(parents=True, exist_ok=True)
    combined = {
        section: pd.concat(parts, ignore_index=True) for section, parts in tables.items()
    }
    output_names = {
        "benchmark": "benchmark_results.csv",
        "calibration": "calibration_results.csv",
        "ablation": "ablation_results.csv",
        "failure_cases": "failure_cases.csv",
        "selective_risk": "selective_risk_results.csv",
    }
    for section, table in combined.items():
        table.to_csv(output_directory / output_names[section], index=False)
    null_dominance: pd.DataFrame | None = None
    headroom_decision_summary: pd.DataFrame | None = None
    dominance_columns = {"dataset_id", "seed", "unit_id", "model", "rmse"}
    has_no_change = "no_change" in set(combined["benchmark"].get("model", []))
    if dominance_columns.issubset(combined["benchmark"].columns) and has_no_change:
        null_dominance = null_dominance_table(combined["benchmark"])
        null_dominance.to_csv(output_directory / "null_dominance_results.csv", index=False)
        headroom_strata = headroom_strata_table(null_dominance)
        headroom_strata.to_csv(output_directory / "headroom_strata_summary.csv", index=False)
        headroom_decisions, headroom_decision_summary = headroom_decision_tables(
            combined["benchmark"]
        )
        headroom_decisions.to_csv(output_directory / "headroom_decision_results.csv", index=False)
        headroom_decision_summary.to_csv(
            output_directory / "headroom_decision_summary.csv", index=False
        )
    macro_columns = {"dataset_id", "study", "context", "perturbation", "model", "rmse"}
    if macro_columns.issubset(combined["benchmark"].columns):
        macro = (
            combined["benchmark"]
            .groupby(
                ["dataset_id", "study", "context", "perturbation", "model"],
                sort=True,
            )["rmse"]
            .agg(["mean", "std", "count"])
            .reset_index()
            .rename(columns={"mean": "rmse_mean", "std": "rmse_std", "count": "n_units"})
        )
        macro.to_csv(output_directory / "benchmark_macro_summary.csv", index=False)
    (output_directory / "run_manifests.json").write_text(
        json.dumps(manifests, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    seed_model_summary = (
        combined["benchmark"]
        .groupby(["dataset_id", "seed", "model"], sort=True)["rmse"]
        .mean()
        .reset_index()
    )
    model_summary = (
        seed_model_summary.groupby("model", sort=True)["rmse"]
        .agg(["mean", "std", "count"])
        .reset_index()
    )
    dataset_model_summary = (
        seed_model_summary.groupby(["dataset_id", "model"], sort=True)["rmse"]
        .agg(["mean", "std", "count"])
        .reset_index()
    )
    calibration_90 = combined["calibration"].loc[
        combined["calibration"]["nominal_coverage"] == 0.9, "coverage_error"
    ]
    selective = combined["selective_risk"]
    lines = [
        "# Generated Benchmark Report",
        "",
        "This report contains executed bounded real-data smoke runs. "
        "It is exploratory, not confirmatory external-generalization evidence.",
        "",
        f"Runs: {len(manifests)}; datasets: {combined['benchmark']['dataset_id'].nunique()}.",
        "",
        "## RMSE Across Seeds",
        "",
        model_summary.to_markdown(index=False, floatfmt=".6f"),
        "",
        "## RMSE By Dataset",
        "",
        dataset_model_summary.to_markdown(index=False, floatfmt=".6f"),
        "",
        "## Calibration And Abstention",
        "",
        f"Mean 90% coverage error: {calibration_90.mean():.6f}.",
        "Mean retained fraction at validation-selected threshold: "
        f"{selective['coverage'].mean():.6f}.",
        f"Mean selective RMSE: {selective['selective_risk'].mean():.6f}.",
        "",
        "The report preserves failures and does not imply improvement over baselines.",
    ]
    if null_dominance is not None:
        insert_at = lines.index(
            "The report preserves failures and does not imply improvement over baselines."
        )
        summary = {
            "null_oracle_fraction": null_dominance["null_is_oracle_best"].mean(),
            "mean_no_change_rmse": null_dominance["no_change_rmse"].mean(),
            "mean_oracle_best_rmse": null_dominance["oracle_best_rmse"].mean(),
            "mean_context_residual_delta_vs_null": null_dominance[
                "context_residual_delta_vs_null"
            ].mean(),
            "mean_null_guarded_delta_vs_null": null_dominance[
                "null_guarded_delta_vs_null"
            ].mean(),
        }
        lines[insert_at:insert_at] = [
            "## Null Dominance And Headroom",
            "",
            "Fraction of benchmark units where no-change is the oracle-best model: "
            f"{summary['null_oracle_fraction']:.6f}.",
            f"Mean no-change RMSE: {summary['mean_no_change_rmse']:.6f}.",
            f"Mean oracle-best RMSE: {summary['mean_oracle_best_rmse']:.6f}.",
            "Mean context-residual RMSE minus no-change RMSE: "
            f"{summary['mean_context_residual_delta_vs_null']:.6f}.",
            "Mean null-guarded RMSE minus no-change RMSE: "
            f"{summary['mean_null_guarded_delta_vs_null']:.6f}.",
            "",
            "## Headroom Strata",
            "",
            (
                "Headroom strata use oracle RMSE only as a diagnostic: "
                "`null_dominated` means no-change is oracle-best; `near_null` means "
                "a non-null model is oracle-best but improves no-change by less than 5% "
                "relative RMSE; `response_headroom` means the oracle relative improvement "
                "is at least 5%."
            ),
            "",
            headroom_strata.to_markdown(index=False, floatfmt=".6f"),
            "",
            "## Headroom-Aware Decision Score",
            "",
            (
                "This evaluation-only score rewards relative RMSE improvement over no-change "
                "only in `response_headroom` units. In `null_dominated` and `near_null` "
                "units, it assigns no reward for tiny gains and penalizes models that are "
                "worse than no-change."
            ),
            "",
            headroom_decision_summary.to_markdown(index=False, floatfmt=".6f")
            if headroom_decision_summary is not None
            else "Headroom decision scores were not available for this fixture.",
            "",
        ]
    (output_directory / "benchmark_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
