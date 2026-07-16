from pathlib import Path

import numpy as np

from perturbshift_uq.evaluation import evaluate_predictions, macro_summary
from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.pseudobulk import build_delta_table
from perturbshift_uq.reporting import RunManifest, write_run_artifacts
from perturbshift_uq.splits import ContextMode, Protocol, build_split


def test_metrics_are_unit_level_and_artifacts_are_machine_readable(tmp_path: Path) -> None:
    dataset = make_synthetic_dataset()
    split = build_split(dataset, Protocol.LEAVE_STUDY_OUT, ("S2",), ContextMode.AVAILABLE)
    table = build_delta_table(dataset, split.test_perturbed_indices, split.test_control_indices)
    metrics = evaluate_predictions(table, np.zeros_like(table.delta))
    assert len(metrics) == len(table.metadata)
    assert {"rmse", "pearson", "spearman", "r2", "top_k_precision"} <= set(metrics)
    assert np.isfinite(macro_summary(metrics)["rmse"])
    paths = write_run_artifacts(
        tmp_path,
        RunManifest(
            "test", dataset.dataset_id, "1", "synthetic", split.split_id, 0, {}, "UNCOMMITTED"
        ),
        metrics,
    )
    assert all(path.exists() for path in paths)
