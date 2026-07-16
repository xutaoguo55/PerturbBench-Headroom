#!/usr/bin/env python3
"""Create a fixed full/leave-one-dataset-out sensitivity summary."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from perturbshift_uq.statistics import dataset_selection_sensitivity


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--reference", default="no_change")
    args = parser.parse_args()
    result = dataset_selection_sensitivity(pd.read_csv(args.benchmark_csv), args.reference)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output_dir / "dataset_selection_sensitivity.csv", index=False)
    print(f"wrote dataset selection sensitivity: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
