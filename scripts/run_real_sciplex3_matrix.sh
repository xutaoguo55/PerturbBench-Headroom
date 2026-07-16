#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHONPATH=src python3 -m perturbshift_uq.cli dataset fetch configs/datasets/sciplex3_a549.json

for seed in 0 1 2; do
  PYTHONPATH=src python3 -m perturbshift_uq.cli real-smoke \
    configs/sciplex3_a549_smoke.json --seed "$seed" \
    --output-dir "reports/real_sciplex3_a549_seed${seed}"
done
PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_sciplex3_a549_seed0 reports/real_sciplex3_a549_seed1 \
  reports/real_sciplex3_a549_seed2 --output-dir reports/real_sciplex3_a549_summary

CONFIGS=(
  configs/schraivogel_chr11_smoke.json
  configs/datlinger_bock_2017_smoke.json
  configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json
  configs/aissa_benevolenskaya_2021_smoke.json
  configs/sciplex3_a549_smoke.json
)
for seed in 0 1 2; do
  for mode in context-available context-unavailable; do
    PYTHONPATH=src python3 -m perturbshift_uq.cli real-study-smoke \
      --seed "$seed" --max-common-genes 20 --context-mode "$mode" \
      --output-dir "reports/real_leave_study_sciplex3_${mode//-/_}_seed${seed}" \
      "${CONFIGS[@]}" SciPlex3_A549
  done
done

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_leave_study_sciplex3_context_available_seed0 \
  reports/real_leave_study_sciplex3_context_available_seed1 \
  reports/real_leave_study_sciplex3_context_available_seed2 \
  --output-dir reports/real_leave_study_sciplex3_summary

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_leave_study_sciplex3_context_unavailable_seed0 \
  reports/real_leave_study_sciplex3_context_unavailable_seed1 \
  reports/real_leave_study_sciplex3_context_unavailable_seed2 \
  --output-dir reports/real_leave_study_sciplex3_unavailable_summary
