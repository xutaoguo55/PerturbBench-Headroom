"""Command line entry points for synthetic, auditable CPU smoke runs."""

from __future__ import annotations

import json
import resource
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import numpy as np
import pandas as pd
import typer

from perturbshift_uq.adapters import AnnDataAdapter, AnnDataFieldMap
from perturbshift_uq.baselines import baseline_catalog
from perturbshift_uq.config import (
    AnnDataSmokeConfig,
    SyntheticSmokeConfig,
    load_anndata_smoke_config,
    load_synthetic_smoke_config,
)
from perturbshift_uq.contracts import PerturbationDataset, concatenate_datasets
from perturbshift_uq.data import (
    DatasetManifest,
    download_registered_file,
    load_manifest,
    load_registry,
)
from perturbshift_uq.evaluation import (
    DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
    DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
    evaluate_predictions,
    macro_summary,
    null_guarded_prediction,
)
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.grn import GeneNetworkPrior, load_gene_network_prior
from perturbshift_uq.leakage import audit_split
from perturbshift_uq.models import ContextResidualModel
from perturbshift_uq.ood_audit import audit_protocol_matrix
from perturbshift_uq.pseudobulk import DeltaTable, build_delta_table
from perturbshift_uq.reporting import (
    RunManifest,
    aggregate_benchmark_runs,
    current_git_revision,
    write_run_artifacts,
)
from perturbshift_uq.splits import ContextMode, Protocol, build_split
from perturbshift_uq.statistics import failure_cases, paired_bootstrap, risk_coverage_curve
from perturbshift_uq.torch_models import TorchContextResidualModel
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


@app.command("real-ood-audit")
def real_ood_audit(
    configs: list[Path],
    output_dir: Path = Path("reports/real_ood_audit"),
    seed: int = 0,
    max_common_genes: int = 256,
) -> None:
    """Audit OOD protocol capability on registered AnnData without fitting a model."""
    if not configs:
        raise typer.BadParameter("at least one AnnData config is required")
    if max_common_genes <= 0:
        raise typer.BadParameter("max_common_genes must be positive")
    common_genes = set.intersection(*[_read_var_names(config) for config in configs])
    if not common_genes:
        raise typer.BadParameter("registered AnnData configs have no shared var_names")
    selected_genes = tuple(sorted(common_genes)[:max_common_genes])
    loaded = [_load_anndata_dataset(config, seed, selected_genes) for config in configs]
    datasets = [item[0] for item in loaded]
    manifests = [item[2] for item in loaded]
    dataset = concatenate_datasets(
        datasets,
        dataset_id="ood_audit_dataset",
        dataset_version="+".join(manifest.version for manifest in manifests),
    )
    results = audit_protocol_matrix(dataset, seed=seed)
    git_revision = current_git_revision(Path.cwd())
    output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_dir / "ood_capability.csv", index=False)
    (output_dir / "ood_capability.json").write_text(
        results.to_json(orient="records", indent=2) + "\n", encoding="utf-8"
    )
    manifest = {
        "git_revision": git_revision,
        "configs": [str(config) for config in configs],
        "source_datasets": [manifest.name for manifest in manifests],
        "seed": seed,
        "common_gene_count": len(common_genes),
        "selected_gene_count": len(selected_genes),
        "n_rows": len(results),
        "supported_rows": int((results["status"] == "supported").sum()),
        "unsupported_rows": int((results["status"] == "unsupported").sum()),
    }
    (output_dir / "ood_capability_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    typer.echo(
        f"real OOD capability audit complete; rows={len(results)}; outputs={output_dir}"
    )


@app.command("report")
def report(run_directories: list[Path], output_dir: Path = Path("reports")) -> None:
    """Aggregate completed run directories into canonical benchmark artifacts."""
    aggregate_benchmark_runs(run_directories, output_dir)
    typer.echo(f"aggregated {len(run_directories)} run(s); outputs={output_dir}")


@app.command("split-audit")
def split_audit(output_dir: Path = Path("reports/split_audit"), seed: int = 0) -> None:
    """Audit every required OOD protocol and context policy on the synthetic fixture."""
    dataset = make_synthetic_dataset(seed=7)
    cases = {
        Protocol.LEAVE_STUDY_OUT: ("S2",),
        Protocol.LEAVE_LABORATORY_OUT: ("L2",),
        Protocol.LEAVE_DONOR_OUT: ("D3",),
        Protocol.LEAVE_CELL_TYPE_OUT: ("B",),
        Protocol.LEAVE_PERTURBATION_OUT: ("P2",),
        Protocol.LEAVE_PERTURBATION_FAMILY_OUT: ("family_2",),
        Protocol.LEAVE_COMBINATION_OUT: ("P1+P2",),
        Protocol.NEW_CONTEXT_NEW_PERTURBATION: ("S2|D3|T", "P2"),
    }
    rows: list[dict[str, object]] = []
    for protocol, held_out in cases.items():
        for mode in ContextMode:
            split = build_split(dataset, protocol, held_out, mode, seed=seed)
            audit = audit_split(dataset, split)
            rows.append(
                {
                    "protocol": protocol.value,
                    "context_mode": mode.value,
                    "held_out_values": list(held_out),
                    "split_id": split.split_id,
                    "train_cells": len(split.train_indices),
                    "calibration_cells": len(split.calibration_indices),
                    "test_perturbed_cells": len(split.test_perturbed_indices),
                    "test_control_cells_exposed": len(split.test_control_indices),
                    "audit_checks": list(audit.checked),
                }
            )
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "split_audit.json").write_text(
        json.dumps(rows, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest = {
        "git_revision": current_git_revision(Path.cwd()),
        "fixture_seed": 7,
        "split_seed": seed,
        "n_protocols": len(cases),
        "n_context_modes": len(ContextMode),
        "n_rows": len(rows),
        "protocols": [protocol.value for protocol in cases],
        "context_modes": [mode.value for mode in ContextMode],
    }
    (output_dir / "split_audit_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    pd.DataFrame(rows).drop(columns=["held_out_values", "audit_checks"]).to_csv(
        output_dir / "split_audit.csv", index=False
    )
    typer.echo(f"audited {len(rows)} protocol/context splits; outputs={output_dir}")


def _non_control(indices: np.ndarray, dataset: PerturbationDataset) -> np.ndarray:
    return indices[~dataset.obs.iloc[indices]["is_control"].to_numpy()]


def _peak_memory_mb() -> float:
    maximum = float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return maximum / (1024.0**2 if sys.platform == "darwin" else 1024.0)


def _optional_grn_prior(
    prior_path: str | None,
    prior_source: str,
    strength: float,
    genes: tuple[str, ...],
) -> GeneNetworkPrior | None:
    if prior_path is None:
        if strength != 0:
            raise typer.BadParameter("grn_strength requires grn_prior_path")
        return None
    return load_gene_network_prior(Path(prior_path), genes, prior_source)


def _fit_context_model(
    settings: SyntheticSmokeConfig | AnnDataSmokeConfig,
    table: DeltaTable,
    dataset: PerturbationDataset,
    training_control_indices: np.ndarray,
    seed: int,
    grn_prior: GeneNetworkPrior | None,
    context_control_indices: np.ndarray | None = None,
) -> ContextResidualModel | TorchContextResidualModel:
    """Construct either optional backend while preserving the shared fit contract."""
    common: dict[str, Any] = {
        "rank": settings.model_rank,
        "ensemble_size": settings.ensemble_size,
        "grn_prior": grn_prior,
        "grn_strength": settings.grn_strength,
    }
    if settings.backend == "sklearn":
        model: ContextResidualModel | TorchContextResidualModel = ContextResidualModel(**common)
    else:
        model = TorchContextResidualModel(
            **common,
            epochs=settings.torch_epochs,
            learning_rate=settings.torch_learning_rate,
            batch_size=settings.torch_batch_size,
            device=settings.device,
        )
    return model.fit(
        table, dataset, training_control_indices, seed=seed,
        context_control_indices=context_control_indices,
    )


def _load_anndata_dataset(
    config: Path,
    seed: int,
    gene_ids: tuple[str, ...] | None = None,
) -> tuple[PerturbationDataset, AnnDataSmokeConfig, DatasetManifest]:
    settings = load_anndata_smoke_config(config)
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
        max_genes=None if gene_ids is not None else settings.max_genes,
        gene_ids=gene_ids,
        library_size_field=settings.library_size_field,
        min_library_size=settings.min_library_size,
        target_sum=settings.target_sum,
        log1p=settings.log1p,
        replicate_with_perturbation=settings.replicate_with_perturbation,
        seed=seed,
    )
    return adapter.load(Path(settings.cache_path), manifest), settings, manifest


def _read_var_names(config: Path) -> set[str]:
    settings = load_anndata_smoke_config(config)
    manifest = load_manifest(Path(settings.manifest_path))
    try:
        import anndata as ad
    except ImportError as error:
        raise typer.BadParameter(
            "AnnData support requires `pip install perturbshift-uq[anndata]`"
        ) from error
    from perturbshift_uq.data import validate_cached_file

    cache_path = Path(settings.cache_path)
    validate_cached_file(cache_path, manifest)
    adata = ad.read_h5ad(cache_path, backed="r")
    try:
        return set(adata.var_names.astype(str))
    finally:
        if adata.file is not None:
            adata.file.close()


def _write_prediction_artifacts(
    output_dir: Path,
    run_manifest: RunManifest,
    metrics: pd.DataFrame,
    model_metrics: pd.DataFrame,
    calibration_rows: list[dict[str, float]],
    selective: dict[str, float],
    threshold: float,
    interval_90: IntervalResult,
    comparisons: list[dict[str, object]],
) -> None:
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
    failure_cases(model_metrics).to_csv(output_dir / "failure_cases.csv", index=False)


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
    grn_prior = _optional_grn_prior(
        settings.grn_prior_path,
        settings.grn_prior_source,
        settings.grn_strength,
        train_table.genes,
    )
    model = _fit_context_model(
        settings, train_table, dataset, training_controls, settings.split_seed, grn_prior
    )
    calibration = model.predict(calibration_table.metadata)
    calibration_scale = np.sqrt(calibration.epistemic_std**2 + calibration.residual_std**2)
    prediction = model.predict(test_table.metadata)
    test_scale = np.sqrt(prediction.epistemic_std**2 + prediction.residual_std**2)
    calibration_rows: list[dict[str, float]] = []
    intervals: dict[float, IntervalResult] = {}
    for coverage in (0.8, 0.9, 0.95):
        calibrator = SplitConformal(coverage).fit(
            calibration_table.delta, calibration.mean, calibration_scale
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
    guard = null_guarded_prediction(
        calibration_table.delta,
        calibration.mean,
        calibration_ood,
        prediction.mean,
        interval_90.ood_score,
        minimum_relative_gain=DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
        minimum_calibration_win_fraction=DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
    )
    model_metrics = evaluate_predictions(test_table, prediction.mean)
    model_metrics.insert(0, "model", "context_residual")
    guarded_metrics = evaluate_predictions(test_table, guard.prediction)
    guarded_metrics.insert(0, "model", "null_guarded_residual")
    baseline_metrics = evaluate_predictions(test_table, model.baseline.predict(test_table.metadata))
    baseline_metrics.insert(0, "model", "global_mean")
    summary = macro_summary(model_metrics).to_dict()
    summary.update(interval_metrics(test_table.delta, interval_90))
    threshold = fit_abstention_threshold(calibration_ood, 0.8)
    selective = selective_risk(
        model_metrics["rmse"].to_numpy(), interval_90.ood_score, threshold
    )
    summary.update(selective)
    model_metrics["ood_score"] = interval_90.ood_score
    guarded_metrics["ood_score"] = interval_90.ood_score
    guarded_metrics["residual_selected_fraction"] = guard.residual_selected_fraction
    metrics = pd.concat([model_metrics, guarded_metrics, baseline_metrics], ignore_index=True)
    manifest = RunManifest(
        run_id=(
            "synthetic-cpu-smoke"
            f"__rank-{settings.model_rank}__ensemble-{settings.ensemble_size}"
        ),
        dataset_id=dataset.dataset_id,
        dataset_version=dataset.dataset_version,
        dataset_checksum=f"synthetic-deterministic-seed-{settings.dataset_seed}",
        split_id=split.split_id,
        seed=settings.split_seed,
        configuration={
            "model": "context_residual",
            **settings.__dict__,
            "null_guard_threshold": guard.threshold,
            "null_guard_residual_selected_fraction": guard.residual_selected_fraction,
            "null_guard_minimum_relative_gain": DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
            "null_guard_minimum_calibration_win_fraction": (
                DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION
            ),
            "grn_mapped_edges": 0 if grn_prior is None else grn_prior.mapped_edges,
            "grn_unmapped_edges": 0 if grn_prior is None else grn_prior.unmapped_edges,
        },
        git_revision=current_git_revision(Path.cwd()),
        started_at_utc=started,
        duration_seconds=time.perf_counter() - start_time,
        peak_memory_mb=_peak_memory_mb(),
        gpu_info=f"backend={settings.backend}; device={getattr(model, 'device_name', 'cpu')}",
    )
    write_run_artifacts(output_dir, manifest, metrics)
    comparison = paired_bootstrap(
        model_metrics,
        baseline_metrics,
        metric="rmse",
        model="context_residual",
        reference="global_mean",
        n_resamples=1_000,
        seed=settings.split_seed,
    )
    pd.DataFrame([comparison.__dict__]).to_csv(output_dir / "ablation_results.csv", index=False)
    failure_cases(model_metrics).to_csv(output_dir / "failure_cases.csv", index=False)
    pd.DataFrame(calibration_rows).to_csv(output_dir / "calibration_results.csv", index=False)
    pd.DataFrame([{"threshold": threshold, **selective}]).to_csv(
        output_dir / "selective_risk.csv", index=False
    )
    risk_coverage_curve(
        model_metrics["rmse"].to_numpy(), interval_90.ood_score
    ).to_csv(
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
    dataset, settings, manifest = _load_anndata_dataset(config, effective_seed)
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

    grn_prior = _optional_grn_prior(
        settings.grn_prior_path,
        settings.grn_prior_source,
        settings.grn_strength,
        train_table.genes,
    )
    model = _fit_context_model(settings, train_table, dataset, controls, effective_seed, grn_prior)
    calibration_prediction = model.predict(calibration_table.metadata)
    calibration_scale = np.sqrt(
        calibration_prediction.epistemic_std**2 + calibration_prediction.residual_std**2
    )
    prediction = model.predict(test_table.metadata)
    test_scale = np.sqrt(prediction.epistemic_std**2 + prediction.residual_std**2)
    model_metrics = evaluate_predictions(test_table, prediction.mean)
    model_metrics.insert(0, "model", "context_residual")
    metric_tables.append(model_metrics)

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
    guard = null_guarded_prediction(
        calibration_table.delta,
        calibration_prediction.mean,
        calibration_ood,
        prediction.mean,
        interval_90.ood_score,
        minimum_relative_gain=DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
        minimum_calibration_win_fraction=DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
    )
    guarded_metrics = evaluate_predictions(test_table, guard.prediction)
    guarded_metrics.insert(0, "model", "null_guarded_residual")
    metric_tables.append(guarded_metrics)
    metrics = pd.concat(metric_tables, ignore_index=True)
    threshold = fit_abstention_threshold(calibration_ood, 0.8)
    selective = selective_risk(
        model_metrics["rmse"].to_numpy(), interval_90.ood_score, threshold
    )
    model_metrics_with_ood = model_metrics.copy()
    model_metrics_with_ood["ood_score"] = interval_90.ood_score

    comparisons = []
    for name in sorted(set(metrics["model"]) - {"context_residual"}):
        reference_metrics = metrics.loc[metrics["model"] == name]
        shared_units = model_metrics[["unit_id", "rmse"]].merge(
            reference_metrics[["unit_id", "rmse"]], on="unit_id", how="inner"
        ).dropna()
        if len(shared_units) < 2:
            # Keep the run auditable, but do not invent an inferential CI for
            # a one-unit smoke split.
            comparisons.append(
                {
                    "metric": "rmse",
                    "model": "context_residual",
                    "reference": name,
                    "point_difference": float(
                        shared_units["rmse_x"].iloc[0] - shared_units["rmse_y"].iloc[0]
                    )
                    if len(shared_units) == 1
                    else float("nan"),
                    "ci_lower": float("nan"),
                    "ci_upper": float("nan"),
                    "n_units": int(len(shared_units)),
                }
            )
            continue
        comparisons.append(
            paired_bootstrap(
                model_metrics,
                reference_metrics,
                metric="rmse",
                model="context_residual",
                reference=name,
                seed=effective_seed,
            ).__dict__
        )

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
            "null_guard_threshold": guard.threshold,
            "null_guard_residual_selected_fraction": guard.residual_selected_fraction,
            "null_guard_minimum_relative_gain": DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
            "null_guard_minimum_calibration_win_fraction": (
                DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION
            ),
            "grn_mapped_edges": 0 if grn_prior is None else grn_prior.mapped_edges,
            "grn_unmapped_edges": 0 if grn_prior is None else grn_prior.unmapped_edges,
        },
        git_revision=current_git_revision(Path.cwd()),
        started_at_utc=started,
        duration_seconds=time.perf_counter() - start_time,
        peak_memory_mb=_peak_memory_mb(),
        gpu_info=f"backend={settings.backend}; device={getattr(model, 'device_name', 'cpu')}",
        exclusions=tuple(settings.excluded_perturbations),
    )
    _write_prediction_artifacts(
        output_dir,
        run_manifest,
        metrics,
        model_metrics_with_ood,
        calibration_rows,
        selective,
        threshold,
        interval_90,
        comparisons,
    )
    typer.echo(
        "real-data CPU smoke complete; "
        f"dataset={manifest.name}; units={len(model_metrics)}; outputs={output_dir}"
    )


def _run_real_ood_prediction(
    dataset: PerturbationDataset,
    settings: AnnDataSmokeConfig,
    manifests: list[DatasetManifest],
    split: Any,
    training_controls: np.ndarray,
    evaluation_controls: np.ndarray,
    context_controls: np.ndarray,
    output_dir: Path,
    effective_seed: int,
    protocol: Protocol,
    held_out_values: tuple[str, ...],
    selected_gene_count: int,
) -> None:
    """Run the shared pseudobulk/UQ pipeline for a frozen multi-study OOD split."""
    started = datetime.now(timezone.utc).isoformat()
    start_time = time.perf_counter()
    _validate_delta_control_support(
        dataset, _non_control(split.train_indices, dataset), training_controls, "training"
    )
    _validate_delta_control_support(
        dataset, _non_control(split.calibration_indices, dataset), training_controls, "calibration"
    )
    _validate_delta_control_support(
        dataset, split.test_perturbed_indices, evaluation_controls, "test"
    )
    train_table = build_delta_table(
        dataset, _non_control(split.train_indices, dataset), training_controls
    )
    calibration_table = build_delta_table(
        dataset, _non_control(split.calibration_indices, dataset), training_controls
    )
    test_table = build_delta_table(
        dataset, split.test_perturbed_indices, evaluation_controls
    )
    metric_tables: list[pd.DataFrame] = []
    for name, baseline in baseline_catalog().items():
        baseline.fit(train_table)
        baseline_metrics = evaluate_predictions(test_table, baseline.predict(test_table.metadata))
        baseline_metrics.insert(0, "model", name)
        metric_tables.append(baseline_metrics)

    grn_prior = _optional_grn_prior(
        settings.grn_prior_path,
        settings.grn_prior_source,
        settings.grn_strength,
        train_table.genes,
    )
    model = _fit_context_model(
        settings,
        train_table,
        dataset,
        training_controls,
        effective_seed,
        grn_prior,
        context_control_indices=context_controls,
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

    calibration_rows: list[dict[str, float]] = []
    intervals: dict[float, IntervalResult] = {}
    for coverage in (0.8, 0.9, 0.95):
        calibrator = SplitConformal(coverage).fit(
            calibration_table.delta, calibration_prediction.mean, calibration_scale
        )
        interval = calibrator.predict_interval(prediction.mean, test_scale)
        intervals[coverage] = interval
        calibration_rows.append(
            {"nominal_coverage": coverage, **interval_metrics(test_table.delta, interval)}
        )
    interval_90 = intervals[0.9]
    calibration_ood = np.mean(calibration_scale, axis=1)
    guard = null_guarded_prediction(
        calibration_table.delta,
        calibration_prediction.mean,
        calibration_ood,
        prediction.mean,
        interval_90.ood_score,
        minimum_relative_gain=DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
        minimum_calibration_win_fraction=DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
    )
    guarded_metrics = evaluate_predictions(test_table, guard.prediction)
    guarded_metrics.insert(0, "model", "null_guarded_residual")
    metric_tables.append(guarded_metrics)
    metrics = pd.concat(metric_tables, ignore_index=True)
    threshold = fit_abstention_threshold(calibration_ood, 0.8)
    selective = selective_risk(
        model_metrics["rmse"].to_numpy(), interval_90.ood_score, threshold
    )
    model_metrics_with_ood = model_metrics.copy()
    model_metrics_with_ood["ood_score"] = interval_90.ood_score
    comparisons = []
    for name in sorted(set(metrics["model"]) - {"context_residual"}):
        reference_metrics = metrics.loc[metrics["model"] == name]
        comparisons.append(
            paired_bootstrap(
                model_metrics,
                reference_metrics,
                metric="rmse",
                model="context_residual",
                reference=name,
                seed=effective_seed,
            ).__dict__
        )
    label = "__".join(held_out_values).replace("/", "_").replace(" ", "_")
    run_manifest = RunManifest(
        run_id=f"multi-study-real-ood__{protocol.value}__{label}",
        dataset_id=dataset.dataset_id,
        dataset_version=dataset.dataset_version,
        dataset_checksum="+".join(manifest.sha256 for manifest in manifests),
        split_id=split.split_id,
        seed=effective_seed,
        configuration={
            "command": "real-ood-smoke",
            "protocol": protocol.value,
            "held_out_values": list(held_out_values),
            "context_mode": split.context_mode.value,
            "selected_gene_count": selected_gene_count,
            "null_guard_threshold": guard.threshold,
            "null_guard_residual_selected_fraction": guard.residual_selected_fraction,
            "null_guard_minimum_relative_gain": DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
            "null_guard_minimum_calibration_win_fraction": (
                DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION
            ),
            "grn_mapped_edges": 0 if grn_prior is None else grn_prior.mapped_edges,
            "grn_unmapped_edges": 0 if grn_prior is None else grn_prior.unmapped_edges,
            "settings": asdict(settings),
        },
        git_revision=current_git_revision(Path.cwd()),
        started_at_utc=started,
        duration_seconds=time.perf_counter() - start_time,
        peak_memory_mb=_peak_memory_mb(),
        gpu_info=f"backend={settings.backend}; device={getattr(model, 'device_name', 'cpu')}",
    )
    _write_prediction_artifacts(
        output_dir,
        run_manifest,
        metrics,
        model_metrics_with_ood,
        calibration_rows,
        selective,
        threshold,
        interval_90,
        comparisons,
    )
    typer.echo(
        "real OOD CPU smoke complete; "
        f"protocol={protocol.value}; held_out={held_out_values}; "
        f"units={len(model_metrics)}; outputs={output_dir}"
    )


def _validate_delta_control_support(
    dataset: PerturbationDataset,
    perturbed_indices: np.ndarray,
    control_indices: np.ndarray,
    partition: str,
) -> None:
    """Fail closed when a partition needs a context control it cannot access."""
    required = set(dataset.obs.iloc[perturbed_indices]["context"].astype(str))
    available = set(dataset.obs.iloc[control_indices]["context"].astype(str))
    missing = sorted(required - available)
    if missing:
        raise typer.BadParameter(
            f"unsupported OOD configuration: {partition} delta construction lacks permitted "
            f"controls for context(s) {missing}; refusing to use evaluation controls "
            "for model fitting"
        )


@app.command("real-ood-smoke")
def real_ood_smoke(
    configs: list[Path],
    protocol: str = typer.Option(..., "--protocol"),
    held_out_value: str = typer.Option(..., "--held-out-value"),
    output_dir: Path = Path("reports/real_ood_smoke"),
    seed: int = 0,
    max_common_genes: int = 256,
    context_mode: str = ContextMode.AVAILABLE.value,
) -> None:
    """Run one frozen multi-AnnData OOD prediction smoke without test-time fitting."""
    if len(configs) < 2:
        raise typer.BadParameter("real-ood-smoke requires at least two AnnData configs")
    try:
        requested_protocol = Protocol(protocol)
    except ValueError as error:
        raise typer.BadParameter(
            f"protocol must be one of: {', '.join(item.value for item in Protocol)}"
        ) from error
    if requested_protocol in {
        Protocol.LEAVE_STUDY_OUT,
        Protocol.LEAVE_LABORATORY_OUT,
        Protocol.LEAVE_DONOR_OUT,
        Protocol.LEAVE_CELL_TYPE_OUT,
        Protocol.LEAVE_PERTURBATION_OUT,
        Protocol.LEAVE_PERTURBATION_FAMILY_OUT,
        Protocol.LEAVE_COMBINATION_OUT,
    }:
        held_out_values: tuple[str, ...] = (held_out_value,)
    else:
        if "::" not in held_out_value:
            raise typer.BadParameter(
                "new-context-new-perturbation requires '<context>::<perturbation>'"
            )
        held_out_values = tuple(held_out_value.split("::", 1))
    if max_common_genes <= 0:
        raise typer.BadParameter("max_common_genes must be positive")
    try:
        requested_context_mode = ContextMode(context_mode)
    except ValueError as error:
        raise typer.BadParameter(
            f"context_mode must be one of: {', '.join(item.value for item in ContextMode)}"
        ) from error
    common_genes = set.intersection(*[_read_var_names(config) for config in configs])
    if not common_genes:
        raise typer.BadParameter("registered AnnData configs have no shared var_names")
    selected_genes = tuple(sorted(common_genes)[:max_common_genes])
    loaded = [_load_anndata_dataset(config, seed, selected_genes) for config in configs]
    datasets = [item[0] for item in loaded]
    settings = [item[1] for item in loaded]
    manifests = [item[2] for item in loaded]
    model_settings = (
        "model_rank",
        "ensemble_size",
        "backend",
        "torch_epochs",
        "torch_learning_rate",
        "torch_batch_size",
        "device",
        "grn_prior_path",
        "grn_prior_source",
        "grn_strength",
    )
    if any(
        any(getattr(setting, name) != getattr(settings[0], name) for name in model_settings)
        for setting in settings[1:]
    ):
        raise typer.BadParameter("real-ood-smoke requires identical settings across configs")
    dataset = concatenate_datasets(
        datasets,
        dataset_id="multi_study_real_ood_smoke",
        dataset_version="+".join(manifest.version for manifest in manifests),
    )
    split = build_split(
        dataset,
        requested_protocol,
        held_out_values,
        requested_context_mode,
        seed=seed,
    )
    audit_split(dataset, split)
    is_control = dataset.obs["is_control"].astype(bool).to_numpy()
    test_contexts = set(dataset.obs.iloc[split.test_perturbed_indices]["context"])
    if requested_protocol in {
        Protocol.LEAVE_STUDY_OUT,
        Protocol.LEAVE_LABORATORY_OUT,
        Protocol.LEAVE_DONOR_OUT,
        Protocol.LEAVE_CELL_TYPE_OUT,
    }:
        held_column = {
            Protocol.LEAVE_STUDY_OUT: "study",
            Protocol.LEAVE_LABORATORY_OUT: "laboratory",
            Protocol.LEAVE_DONOR_OUT: "donor",
            Protocol.LEAVE_CELL_TYPE_OUT: "cell_type",
        }[requested_protocol]
        evaluation_controls = np.flatnonzero(
            is_control & dataset.obs[held_column].isin(held_out_values).to_numpy()
        )
    else:
        evaluation_controls = np.flatnonzero(
            is_control & dataset.obs["context"].isin(test_contexts).to_numpy()
        )
    training_controls = np.setdiff1d(
        np.flatnonzero(is_control), evaluation_controls, assume_unique=False
    )
    if not len(training_controls) or not len(evaluation_controls):
        raise typer.BadParameter(
            "real-ood-smoke requires non-empty training and evaluation controls"
        )
    context_controls = (
        np.concatenate((training_controls, evaluation_controls))
        if requested_context_mode == ContextMode.AVAILABLE
        else training_controls
    )
    _run_real_ood_prediction(
        dataset,
        settings[0],
        manifests,
        split,
        training_controls,
        evaluation_controls,
        context_controls,
        output_dir,
        seed,
        requested_protocol,
        held_out_values,
        len(selected_genes),
    )


@app.command("real-study-smoke")
def real_study_smoke(
    configs: list[Path],
    held_out_study: str,
    output_dir: Path = Path("reports/real_study_smoke"),
    seed: int = 0,
    max_common_genes: int = 256,
    context_mode: str = ContextMode.AVAILABLE.value,
) -> None:
    """Run a bounded multi-AnnData leave-study-out CPU smoke benchmark."""
    if len(configs) < 2:
        raise typer.BadParameter("real-study-smoke requires at least two AnnData configs")
    if max_common_genes <= 0:
        raise typer.BadParameter("max_common_genes must be positive")
    try:
        requested_context_mode = ContextMode(context_mode)
    except ValueError as error:
        raise typer.BadParameter(
            f"context_mode must be one of: {', '.join(mode.value for mode in ContextMode)}"
        ) from error
    started = datetime.now(timezone.utc).isoformat()
    start_time = time.perf_counter()
    common_genes = set.intersection(*[_read_var_names(config) for config in configs])
    if not common_genes:
        raise typer.BadParameter("registered AnnData configs have no shared var_names")
    selected_genes = tuple(sorted(common_genes)[:max_common_genes])
    loaded = [_load_anndata_dataset(config, seed, selected_genes) for config in configs]
    datasets = [item[0] for item in loaded]
    settings = [item[1] for item in loaded]
    manifests = [item[2] for item in loaded]
    dataset = concatenate_datasets(
        datasets,
        dataset_id="multi_study_real_smoke",
        dataset_version="+".join(manifest.version for manifest in manifests),
    )
    available_studies = set(dataset.obs["study"].astype(str))
    if held_out_study not in available_studies:
        raise typer.BadParameter(
            f"held_out_study={held_out_study!r} is not present; "
            f"available={sorted(available_studies)}"
        )
    split = build_split(
        dataset,
        Protocol.LEAVE_STUDY_OUT,
        (held_out_study,),
        requested_context_mode,
        seed=seed,
    )
    audit_split(dataset, split)
    is_control = dataset.obs["is_control"].astype(bool).to_numpy()
    held = (dataset.obs["study"].astype(str) == held_out_study).to_numpy()
    training_controls = np.flatnonzero(is_control & ~held)
    evaluation_controls = np.flatnonzero(is_control & held)
    if not len(evaluation_controls):
        raise typer.BadParameter("held-out study has no controls for offline evaluation")
    context_controls = (
        np.concatenate((training_controls, evaluation_controls))
        if requested_context_mode == ContextMode.AVAILABLE
        else training_controls
    )
    train_table = build_delta_table(
        dataset, _non_control(split.train_indices, dataset), training_controls
    )
    calibration_table = build_delta_table(
        dataset, _non_control(split.calibration_indices, dataset), training_controls
    )
    test_table = build_delta_table(
        dataset, split.test_perturbed_indices, evaluation_controls
    )

    metric_tables: list[pd.DataFrame] = []
    for name, baseline in baseline_catalog().items():
        baseline.fit(train_table)
        baseline_metrics = evaluate_predictions(test_table, baseline.predict(test_table.metadata))
        baseline_metrics.insert(0, "model", name)
        metric_tables.append(baseline_metrics)

    grn_path = settings[0].grn_prior_path
    grn_source = settings[0].grn_prior_source
    grn_strength = settings[0].grn_strength
    model_rank = settings[0].model_rank
    ensemble_size = settings[0].ensemble_size
    backend = settings[0].backend
    torch_settings = (
        settings[0].torch_epochs,
        settings[0].torch_learning_rate,
        settings[0].torch_batch_size,
        settings[0].device,
    )
    for setting in settings[1:]:
        if (
            setting.grn_prior_path != grn_path
            or setting.grn_prior_source != grn_source
            or setting.grn_strength != grn_strength
            or setting.model_rank != model_rank
            or setting.ensemble_size != ensemble_size
            or setting.backend != backend
            or (
                setting.torch_epochs,
                setting.torch_learning_rate,
                setting.torch_batch_size,
                setting.device,
            ) != torch_settings
        ):
            raise typer.BadParameter(
                "real-study-smoke requires identical GRN and model settings"
            )
    grn_prior = _optional_grn_prior(
        grn_path,
        grn_source,
        grn_strength,
        train_table.genes,
    )
    model = _fit_context_model(
        settings[0],
        train_table,
        dataset,
        training_controls,
        seed,
        grn_prior,
        context_control_indices=context_controls,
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
    guard = null_guarded_prediction(
        calibration_table.delta,
        calibration_prediction.mean,
        calibration_ood,
        prediction.mean,
        interval_90.ood_score,
        minimum_relative_gain=DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
        minimum_calibration_win_fraction=DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION,
    )
    guarded_metrics = evaluate_predictions(test_table, guard.prediction)
    guarded_metrics.insert(0, "model", "null_guarded_residual")
    metric_tables.append(guarded_metrics)
    metrics = pd.concat(metric_tables, ignore_index=True)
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
            seed=seed,
        )
        comparisons.append(comparison.__dict__)

    run_manifest = RunManifest(
        run_id=f"multi-study-real-cpu-smoke__held-out-{held_out_study}",
        dataset_id=dataset.dataset_id,
        dataset_version=dataset.dataset_version,
        dataset_checksum="+".join(manifest.sha256 for manifest in manifests),
        split_id=split.split_id,
        seed=seed,
        configuration={
            "command": "real-study-smoke",
            "configs": [str(config) for config in configs],
            "held_out_study": held_out_study,
            "context_mode": requested_context_mode.value,
            "null_guard_threshold": guard.threshold,
            "null_guard_residual_selected_fraction": guard.residual_selected_fraction,
            "null_guard_minimum_relative_gain": DEFAULT_NULL_GUARD_MINIMUM_RELATIVE_GAIN,
            "null_guard_minimum_calibration_win_fraction": (
                DEFAULT_NULL_GUARD_MINIMUM_CALIBRATION_WIN_FRACTION
            ),
            "grn_mapped_edges": 0 if grn_prior is None else grn_prior.mapped_edges,
            "grn_unmapped_edges": 0 if grn_prior is None else grn_prior.unmapped_edges,
            "source_datasets": [manifest.name for manifest in manifests],
            "common_gene_count": len(common_genes),
            "selected_gene_count": len(selected_genes),
            "selected_genes": list(selected_genes),
            "settings": [asdict(setting) for setting in settings],
        },
        git_revision=current_git_revision(Path.cwd()),
        started_at_utc=started,
        duration_seconds=time.perf_counter() - start_time,
        peak_memory_mb=_peak_memory_mb(),
        gpu_info=f"backend={backend}; device={getattr(model, 'device_name', 'cpu')}",
    )
    _write_prediction_artifacts(
        output_dir,
        run_manifest,
        metrics,
        model_metrics_with_ood,
        calibration_rows,
        selective,
        threshold,
        interval_90,
        comparisons,
    )
    typer.echo(
        "real-study CPU smoke complete; "
        f"held_out_study={held_out_study}; genes={len(selected_genes)}; "
        f"units={len(model_metrics)}; outputs={output_dir}"
    )


if __name__ == "__main__":
    app()
