"""Demo: run PGAA on the PerturbShift-UQ synthetic fixture via the bridge.

This script is a smoke test for the pgaa_bridge module. It does not produce
biological evidence; the fixture is synthetic.
"""

from __future__ import annotations

from perturbshift_uq.fixtures import make_synthetic_dataset
from perturbshift_uq.pgaa_bridge import (
    aggregate_unit_headroom,
    extract_pgaa_inputs,
    run_pgaa,
    run_pgaa_for_dataset_perturbation,
    summarize_pgaa_by_gene,
)


def main() -> None:
    dataset = make_synthetic_dataset(seed=7, cells_per_unit=8)
    print(f"Synthetic dataset: {dataset.n_cells} cells x {dataset.n_genes} genes")

    # Demo 1: explicit input extraction for P1 (target = GENE1).
    inputs = extract_pgaa_inputs(dataset, "P1", target_gene="GENE1")
    print(
        f"\nP1 contrast: {len(inputs.perturbed_idx)} perturbed, {len(inputs.control_idx)} control"
    )

    result = run_pgaa(inputs, run_s1=True, run_s2=True, n_perms_s1=200, n_bins_s2=10)
    merged = summarize_pgaa_by_gene(result)
    print("\nTop 5 genes by PGAA-W z-score:")
    print(
        merged.sort_values("z_score", ascending=False)[["gene", "z_score", "p_value_perm"]].head()
    )

    # Demo 2: convenience wrapper with auto target extraction.
    result2 = run_pgaa_for_dataset_perturbation(
        dataset,
        "P2",
        target_gene="GENE3",
        run_s1=True,
        run_s2=True,
        n_perms_s1=200,
        n_bins_s2=10,
    )
    summary = aggregate_unit_headroom(result2, top_k=3)
    print("\nP2 unit-level PGAA headroom summary:")
    for key, value in summary.items():
        print(f"  {key}: {value:.4f}" if isinstance(value, float) else f"  {key}: {value}")


if __name__ == "__main__":
    main()
