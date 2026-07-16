#!/usr/bin/env sh
set -eu

for seed in 0 1 2; do
  python3 -m perturbshift_uq.cli smoke \
    --config "configs/synthetic_seed_${seed}.json" \
    --output-dir "reports/synthetic_seed_${seed}"
done
