"""Command line entry points for synthetic, auditable CPU smoke runs."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import typer

from perturbshift_uq.evaluation import evaluate_predictions, macro_summary
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.models import ContextResidualModel
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.reporting import RunManifest, current_git_revision, write_run_artifacts
from perturbshift_uq.splits import ContextMode, Protocol, build_split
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


def _non_control(indices: np.ndarray, dataset: object) -> np.ndarray:
    return indices[~dataset.obs.iloc[indices]["is_control"].to_numpy()]


@app.command("smoke")
def smoke(output_dir: Path = Path("reports/smoke")) -> None:
    """Run synthetic data through split, audit, residual prediction, UQ, and report writing."""
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE, seed=0)
    training_controls = np.flatnonzero(
        dataset.obs["is_control"].to_numpy() & (dataset.obs["study"] != "S2").to_numpy()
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
        train_table, dataset, training_controls
    )
    calibration = model.predict(calibration_table.metadata)
    calibration_scale = np.sqrt(calibration.epistemic_std**2 + calibration.residual_std**2)
    conformal = SplitConformal(0.9).fit(
        calibration_table.delta, calibration.mean, calibration_scale
    )
    prediction = model.predict(test_table.metadata)
    test_scale = np.sqrt(prediction.epistemic_std**2 + prediction.residual_std**2)
    interval = conformal.predict_interval(prediction.mean, test_scale)
    metrics = evaluate_predictions(test_table, prediction.mean)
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
        dataset_checksum="synthetic-deterministic-seed-7",
        split_id=split.split_id,
        seed=0,
        configuration={"model": "context_residual", "nominal_coverage": 0.9},
        git_revision=current_git_revision(Path.cwd()),
    )
    write_run_artifacts(output_dir, manifest, metrics)
    typer.echo(
        f"synthetic CPU smoke complete; macro RMSE={summary['rmse']:.4f}; outputs={output_dir}"
    )


if __name__ == "__main__":
    app()
