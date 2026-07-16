"""Command line entry points for synthetic, auditable CPU smoke runs."""

from __future__ import annotations

import resource
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import typer

from perturbshift_uq.adapters import AnnDataAdapter, AnnDataFieldMap
from perturbshift_uq.baselines import baseline_catalog
from perturbshift_uq.config import load_anndata_smoke_config, load_synthetic_smoke_config
from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.data import download_registered_file, load_manifest, load_registry
from perturbshift_uq.evaluation import evaluate_predictions, macro_summary
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.leakage import audit_split
from perturbshift_uq.models import ContextResidualModel
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.reporting import (
    RunManifest,
    aggregate_benchmark_runs,
    current_git_revision,
    write_run_artifacts,
)
from perturbshift_uq.splits import ContextMode, Protocol, build_split
from perturbshift_uq.statistics import failure_cases, paired_bootstrap, risk_coverage_curve
from perturbshift_uq.uncertainty import (
    IntervalResult,
    SplitConformal,
    fit_abstention_threshold,
    interval_metrics,
    selective_risk,
)

app = typer.Typer(no_args_is_help=True)
dataset_app = typer.Typer(no_args_is_help=True)
app.add_typer(dataset_app, name="dataset")


@app.callback()
def main() -> None:
    """Auditable perturbation-response prediction commands."""


@dataset_app.command("validate")
def validate_dataset_registry(registry_dir: Path = Path("configs/datasets")) -> None:
    """Validate all registered dataset manifests without downloading data."""
    manifests = load_registry(registry_dir)
    typer.echo(f"validated {len(manifests)} dataset manifest(s)")


@dataset_app.command("fetch")
def fetch_dataset(manifest_path: Path, cache_dir: Path = Path("data/cache")) -> None:
    """Fetch one pre-registered dataset with resume, size, and checksum enforcement."""
    manifest = load_manifest(manifest_path)
    destination = download_registered_file(manifest, cache_dir)
    typer.echo(f"verified dataset cache: {destination}")


@app.command("report")
def report(run_directories: list[Path], output_dir: Path = Path("reports")) -> None:
    """Aggregate completed run directories into canonical benchmark artifacts."""
    aggregate_benchmark_runs(run_directories, output_dir)
    typer.echo(f"aggregated {len(run_directories)} run(s); outputs={output_dir}")


def _non_control(indices: np.ndarray, dataset: PerturbationDataset) -> np.ndarray:
    return indices[~dataset.obs.iloc[indices]["is_control"].to_numpy()]


def _peak_memory_mb() -> float:
    maximum = float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return maximum / (1024.0**2 if sys.platform == "darwin" else 1024.0)


@app.command("smoke")
def smoke(output_dir: Path = Path("reports/smoke"), config: Optional[Path] = None) -> None:
    """Run synthetic data through split, audit, residual prediction, UQ, and report writing."""
    started = datetime.now(timezone.utc).isoformat()
    start_time = time.perf_counter()
    settings = load_synthetic_smoke_config(config)
    dataset = make_synthetic_dataset(seed=settings.dataset_seed)
    split = build_split(
        dataset,
        Protocol.LEAVE_STUDY_OUT,
        (settings.held_out_study,),
        ContextMode(settings.context_mode),
        seed=settings.split_seed,
    )
    audit_split(dataset, split)
    training_controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy()
        & (dataset.obs["study"] != settings.held_out_study).to_numpy()
    )
    train_table = build_delta_table(
        dataset, _non_control(split.train_indices, dataset), training_controls
    )
    calibration_table = build_delta_table(
        dataset, _non_control(split.calibration_indices, dataset), training_controls
    )
    test_table = build_delta_table(
        dataset, split.test_perturbed_indices, split.test_control_indices
    )
    model = ContextResidualModel(rank=2, ensemble_size=3).fit(
        train_table, dataset, training_controls, seed=settings.split_seed
    )
    calibration = model.predict(calibration_table.metadata)
    calibration_scale = np.sqrt(calibration.epistemic_std**2 + calibration.residual_std**2)
    conformal = SplitConformal(settings.nominal_coverage).fit(
        calibration_table.delta, calibration.mean, calibration_scale
    )
    prediction = model.predict(test_table.metadata)
    test_scale = np.sqrt(prediction.epistemic_std**2 + prediction.residual_std**2)
    interval = conformal.predict_interval(prediction.mean, test_scale)
    metrics = evaluate_predictions(test_table, prediction.mean)
    baseline_metrics = evaluate_predictions(test_table, model.baseline.predict(test_table.metadata))
    summary = macro_summary(metrics).to_dict()
    summary.update(interval_metrics(test_table.delta, interval))
    threshold = fit_abstention_threshold(
        conformal.predict_interval(calibration.mean, calibration_scale).ood_score, 0.8
    )
    summary.update(selective_risk(metrics["rmse"].to_numpy(), interval.ood_score, threshold))
    metrics["ood_score"] = interval.ood_score
    manifest = RunManifest(
        run_id="synthetic-cpu-smoke",
        dataset_id=dataset.dataset_id,
        dataset_version=dataset.dataset_version,
        dataset_checksum=f"synthetic-deterministic-seed-{settings.dataset_seed}",
        split_id=split.split_id,
        seed=settings.split_seed,
        configuration={"model": "context_residual", **settings.__dict__},
        git_revision=current_git_revision(Path.cwd()),
        started_at_utc=started,
        duration_seconds=time.perf_counter() - start_time,
        peak_memory_mb=_peak_memory_mb(),
        gpu_info="not used; CPU smoke command",
    )
    write_run_artifacts(output_dir, manifest, metrics)
    comparison = paired_bootstrap(
        metrics,
        baseline_metrics,
        metric="rmse",
        model="context_residual",
        reference="global_mean",
        n_resamples=1_000,
        seed=settings.split_seed,
    )
    pd.DataFrame([comparison.__dict__]).to_csv(output_dir / "ablation_results.csv", index=False)
    failure_cases(metrics).to_csv(output_dir / "failure_cases.csv", index=False)
    calibration_table_out = pd.DataFrame([interval_metrics(test_table.delta, interval)])
    calibration_table_out.to_csv(output_dir / "calibration_results.csv", index=False)
    risk_coverage_curve(metrics["rmse"].to_numpy(), interval.ood_score).to_csv(
        output_dir / "risk_coverage.csv", index=False
    )
    typer.echo(
        f"synthetic CPU smoke complete; macro RMSE={summary['rmse']:.4f}; outputs={output_dir}"
    )


@app.command("real-smoke")
def real_smoke(
    config: Path,
    output_dir: Path = Path("reports/real_smoke"),
    seed: Optional[int] = None,
) -> None:
    """Run one registered, bounded AnnData perturbation-out benchmark on CPU."""
    started = datetime.now(timezone.utc).isoformat()
    start_time = time.perf_counter()
    settings = load_anndata_smoke_config(config)
    effective_seed = settings.split_seed if seed is None else seed
    manifest = load_manifest(Path(settings.manifest_path))
    fields = AnnDataFieldMap(
        **settings.fields,
        control_values=settings.control_values,
    )
    adapter = AnnDataAdapter(
        fields,
        constant_fields=settings.constant_fields,
        included_perturbations=settings.included_perturbations,
        excluded_perturbations=settings.excluded_perturbations,
        max_cells_per_perturbation_replicate=(
            settings.max_cells_per_perturbation_replicate
        ),
        max_genes=settings.max_genes,
        library_size_field=settings.library_size_field,
        target_sum=settings.target_sum,
        log1p=settings.log1p,
        replicate_with_perturbation=settings.replicate_with_perturbation,
        seed=effective_seed,
    )
    dataset = adapter.load(Path(settings.cache_path), manifest)
    split = build_split(
        dataset,
        Protocol.LEAVE_PERTURBATION_OUT,
        (settings.held_out_perturbation,),
        ContextMode.AVAILABLE,
        seed=effective_seed,
    )
    audit_split(dataset, split)
    controls = split.test_control_indices
    train_table = build_delta_table(dataset, _non_control(split.train_indices, dataset), controls)
    calibration_table = build_delta_table(
        dataset, _non_control(split.calibration_indices, dataset), controls
    )
    test_table = build_delta_table(dataset, split.test_perturbed_indices, controls)

    metric_tables: list[pd.DataFrame] = []
    for name, baseline in baseline_catalog().items():
        baseline.fit(train_table)
        baseline_metrics = evaluate_predictions(test_table, baseline.predict(test_table.metadata))
        baseline_metrics.insert(0, "model", name)
        metric_tables.append(baseline_metrics)

    model = ContextResidualModel(rank=2, ensemble_size=3).fit(
        train_table, dataset, controls, seed=effective_seed
    )
    calibration_prediction = model.predict(calibration_table.metadata)
    calibration_scale = np.sqrt(
        calibration_prediction.epistemic_std**2 + calibration_prediction.residual_std**2
    )
    prediction = model.predict(test_table.metadata)
    test_scale = np.sqrt(prediction.epistemic_std**2 + prediction.residual_std**2)
    model_metrics = evaluate_predictions(test_table, prediction.mean)
    model_metrics.insert(0, "model", "context_residual")
    metric_tables.append(model_metrics)
    metrics = pd.concat(metric_tables, ignore_index=True)

    calibration_rows: list[dict[str, float]] = []
    intervals: dict[float, IntervalResult] = {}
    for coverage in (0.8, 0.9, 0.95):
        calibrator = SplitConformal(coverage).fit(
            calibration_table.delta, calibration_prediction.mean, calibration_scale
        )
        interval = calibrator.predict_interval(prediction.mean, test_scale)
        intervals[coverage] = interval
        calibration_rows.append(
            {
                "nominal_coverage": coverage,
                **interval_metrics(test_table.delta, interval),
            }
        )
    interval_90 = intervals[0.9]
    calibration_ood = np.mean(calibration_scale, axis=1)
    threshold = fit_abstention_threshold(calibration_ood, 0.8)
    selective = selective_risk(
        model_metrics["rmse"].to_numpy(), interval_90.ood_score, threshold
    )
    model_metrics_with_ood = model_metrics.copy()
    model_metrics_with_ood["ood_score"] = interval_90.ood_score

    comparisons = []
    for name in sorted(set(metrics["model"]) - {"context_residual"}):
        reference_metrics = metrics.loc[metrics["model"] == name]
        comparison = paired_bootstrap(
            model_metrics,
            reference_metrics,
            metric="rmse",
            model="context_residual",
            reference=name,
            seed=effective_seed,
        )
        comparisons.append(comparison.__dict__)

    run_manifest = RunManifest(
        run_id=f"{manifest.name}-real-cpu-smoke",
        dataset_id=manifest.name,
        dataset_version=manifest.version,
        dataset_checksum=manifest.sha256,
        split_id=split.split_id,
        seed=effective_seed,
        configuration={
            "command": "real-smoke",
            **asdict(settings),
            "effective_seed": effective_seed,
        },
        git_revision=current_git_revision(Path.cwd()),
        started_at_utc=started,
        duration_seconds=time.perf_counter() - start_time,
        peak_memory_mb=_peak_memory_mb(),
        gpu_info="not used; CPU real-smoke command",
        exclusions=tuple(settings.excluded_perturbations),
    )
    write_run_artifacts(output_dir, run_manifest, metrics)
    summary = metrics.groupby("model", sort=True).mean(numeric_only=True).reset_index()
    summary.to_csv(output_dir / "benchmark_summary.csv", index=False)
    pd.DataFrame(comparisons).to_csv(output_dir / "ablation_results.csv", index=False)
    pd.DataFrame(calibration_rows).to_csv(
        output_dir / "calibration_results.csv", index=False
    )
    pd.DataFrame([{"threshold": threshold, **selective}]).to_csv(
        output_dir / "selective_risk.csv", index=False
    )
    risk_coverage_curve(
        model_metrics["rmse"].to_numpy(), interval_90.ood_score
    ).to_csv(output_dir / "risk_coverage.csv", index=False)
    failure_cases(model_metrics_with_ood).to_csv(
        output_dir / "failure_cases.csv", index=False
    )
    typer.echo(
        "real-data CPU smoke complete; "
        f"dataset={manifest.name}; units={len(model_metrics)}; outputs={output_dir}"
    )


if __name__ == "__main__":
    app()
