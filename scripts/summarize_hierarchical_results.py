#!/usr/bin/env python3
"""Create a dataset-macro paired-bootstrap summary from frozen benchmark rows."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from perturbshift_uq.statistics import hierarchical_paired_summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--n-resamples", type=int, default=2_000)
    args = parser.parse_args()
    metrics = pd.read_csv(args.benchmark_csv)
    summary, comparisons = hierarchical_paired_summary(
        metrics, n_resamples=args.n_resamples, seed=args.seed
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.output_dir / "hierarchical_model_summary.csv", index=False)
    comparisons.to_csv(args.output_dir / "hierarchical_paired_bootstrap.csv", index=False)
    print(f"wrote hierarchical summary: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
