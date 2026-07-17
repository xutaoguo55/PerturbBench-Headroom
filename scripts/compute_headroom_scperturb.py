"""Batch-compute PGAA headroom for all perturbations in a registered dataset.

Output: a TSV with one row per perturbation and PGAA-W/PGAA-H headroom metrics.
This table can later be merged with PerturbShift-UQ benchmark_results.csv for
headroom-aware selective prediction analysis.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import anndata as ad
import pandas as pd

from perturbshift_uq.adapters import AnnDataAdapter, AnnDataFieldMap
from perturbshift_uq.data import load_manifest
from perturbshift_uq.pgaa_bridge import (
    aggregate_unit_headroom,
    default_perturbation_to_target,
    run_pgaa_for_dataset_perturbation,
)


def build_gene_list(cache_path: Path, target_gene: str, max_genes: int = 512) -> list[str]:
    adata = ad.read_h5ad(cache_path, backed="r")
    var_names = adata.var_names.astype(str).tolist()
    adata.file.close()
    selected = var_names[:max_genes]
    if target_gene not in selected and target_gene in var_names:
        selected = selected[:-1] + [target_gene]
    return selected


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch PGAA headroom for a dataset")
    parser.add_argument("config", type=Path, help="Path to smoke config JSON")
    parser.add_argument("--output", type=Path, required=True, help="Output TSV path")
    parser.add_argument("--n-perms-s1", type=int, default=2000)
    parser.add_argument("--n-bins-s2", type=int, default=20)
    parser.add_argument("--max-genes", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--target-map",
        type=str,
        default="{}",
        help=(
            'JSON object mapping perturbation labels to target gene symbols, '
            'e.g. \'{"PDL1":"CD274"}\''
        ),
    )
    args = parser.parse_args(argv)
    target_map = json.loads(args.target_map)

    config = json.loads(args.config.read_text())
    manifest = load_manifest(Path(config["manifest_path"]))
    cache_path = Path(config["cache_path"])

    fields = AnnDataFieldMap(**config["fields"], control_values=tuple(config["control_values"]))

    rows: list[dict[str, object]] = []
    perturbations = [
        p for p in config["included_perturbations"] if p not in config["control_values"]
    ]

    for perturbation in perturbations:
        print(f"\n=== {perturbation} ===")
        explicit_target = target_map.get(perturbation)
        target_gene = (
            explicit_target or default_perturbation_to_target(perturbation) or perturbation
        )
        gene_ids = build_gene_list(cache_path, target_gene, max_genes=args.max_genes)
        adapter = AnnDataAdapter(
            fields,
            constant_fields=config.get("constant_fields"),
            included_perturbations=[perturbation, *config["control_values"]],
            excluded_perturbations=config.get("excluded_perturbations", []),
            max_cells_per_perturbation_replicate=config.get("max_cells_per_perturbation_replicate"),
            gene_ids=gene_ids,
            library_size_field=config.get("library_size_field"),
            min_library_size=config.get("min_library_size"),
            target_sum=config.get("target_sum", 10_000.0),
            log1p=config.get("log1p", False),
            replicate_with_perturbation=config.get("replicate_with_perturbation", False),
            seed=config.get("split_seed", 0),
        )
        dataset = adapter.load(cache_path, manifest)
        print(f"Loaded {dataset.n_cells} cells x {dataset.n_genes} genes")

        result = run_pgaa_for_dataset_perturbation(
            dataset,
            perturbation,
            target_gene=target_gene,
            run_s1=True,
            run_s2=True,
            n_perms_s1=args.n_perms_s1,
            n_bins_s2=args.n_bins_s2,
            random_state=args.seed,
        )
        summary = aggregate_unit_headroom(result, top_k=50)
        summary["perturbation"] = perturbation
        summary["target_gene"] = target_gene
        summary["dataset_id"] = manifest.name
        summary["n_cells"] = dataset.n_cells
        summary["n_genes"] = dataset.n_genes
        rows.append(summary)

    df = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, sep="\t", index=False)
    print(f"\nWrote {args.output} ({len(df)} perturbations)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
