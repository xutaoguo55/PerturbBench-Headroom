"""Command line entry points for synthetic, auditable CPU smoke runs."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import typer

from perturbshift_uq.config import load_synthetic_smoke_config
from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.evaluation import evaluate_predictions, macro_summary
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.models import ContextResidualModel
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.reporting import RunManifest, current_git_revision, write_run_artifacts
from perturbshift_uq.splits import ContextMode, Protocol, build_split
from perturbshift_uq.statistics import failure_cases, paired_bootstrap, risk_coverage_curve
from perturbshift_uq.uncertainty import (
    SplitConformal,
    fit_abstention_threshold,
    interval_metrics,
    selective_risk,
)

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """Auditable perturbation-response prediction commands."""


def _non_control(indices: np.ndarray, dataset: PerturbationDataset) -> np.ndarray:
    return indices[~dataset.obs.iloc[indices]["is_control"].to_numpy()]


@app.command("smoke")
def smoke(output_dir: Path = Path("reports/smoke"), config: Optional[Path] = None) -> None:
    """Run synthetic data through split, audit, residual prediction, UQ, and report writing."""
    settings = load_synthetic_smoke_config(config)
    dataset = make_synthetic_dataset(seed=settings.dataset_seed)
    split = build_split(
        dataset,
        Protocol.LEAVE_STUDY_OUT,
        (settings.held_out_study,),
        ContextMode(settings.context_mode),
        seed=settings.split_seed,
    )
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


if __name__ == "__main__":
    app()
