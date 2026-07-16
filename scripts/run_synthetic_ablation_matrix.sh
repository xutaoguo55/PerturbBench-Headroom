#!/usr/bin/env bash
set -euo pipefail

# Small CPU-only engineering matrix; no external data or GPU is required.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

declare -a RUNS=(
  "configs/synthetic_capacity_rank1.json reports/synthetic_ablation_rank1"
  "configs/synthetic_smoke.json reports/synthetic_ablation_rank2"
  "configs/synthetic_capacity_rank4.json reports/synthetic_ablation_rank4"
  "configs/synthetic_grn_smoke.json reports/synthetic_ablation_grn"
)

for entry in "${RUNS[@]}"; do
  read -r config output_dir <<<"${entry}"
  rm -rf "${output_dir}"
  PYTHONPATH=src python3 -m perturbshift_uq.cli smoke \
    --config "${config}" --output-dir "${output_dir}"
done

rm -rf reports/synthetic_ablation_summary
PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/synthetic_ablation_rank1 \
  reports/synthetic_ablation_rank2 \
  reports/synthetic_ablation_rank4 \
  reports/synthetic_ablation_grn \
  --output-dir reports/synthetic_ablation_summary

echo "synthetic ablation matrix complete; outputs=reports/synthetic_ablation_summary"
