#!/usr/bin/env bash
set -eu

for seed in 0 1 2; do
  PYTHONPATH=src python3 -m perturbshift_uq.cli real-smoke \
    configs/datlinger_bock_2021_smoke.json \
    --seed "${seed}" \
    --output-dir "reports/real_datlinger_bock_2021_seed${seed}"
done

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_datlinger_bock_2021_seed0 \
  reports/real_datlinger_bock_2021_seed1 \
  reports/real_datlinger_bock_2021_seed2 \
  --output-dir reports/datlinger_bock_2021_smoke_summary
