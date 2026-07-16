#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

CONFIGS=(
  configs/schraivogel_chr11_smoke.json
  configs/datlinger_bock_2017_smoke.json
  configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json
  configs/aissa_benevolenskaya_2021_smoke.json
  configs/datlinger_bock_2021_smoke.json
)

for mode in context-available context-unavailable; do
  for seed in 0 1 2; do
    output="reports/real_leave_study_datlinger2021_${mode//-/_}_seed${seed}"
    PYTHONPATH=src python3 -m perturbshift_uq.cli real-study-smoke \
      --seed "$seed" --context-mode "$mode" --max-common-genes 64 \
      --output-dir "$output" "${CONFIGS[@]}" DatlingerBock2021
  done
  PYTHONPATH=src python3 -m perturbshift_uq.cli report \
    reports/real_leave_study_datlinger2021_${mode//-/_}_seed0 \
    reports/real_leave_study_datlinger2021_${mode//-/_}_seed1 \
    reports/real_leave_study_datlinger2021_${mode//-/_}_seed2 \
    --output-dir reports/leave_study_datlinger2021_${mode//-/_}_summary
done
