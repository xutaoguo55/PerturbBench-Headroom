#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

declare -a CONFIGS=(
  "configs/papalexi_satija_2021_capacity_rank1.json reports/real_papalexi_capacity_rank1"
  "configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json reports/real_papalexi_capacity_rank2"
  "configs/papalexi_satija_2021_capacity_rank4.json reports/real_papalexi_capacity_rank4"
)

for entry in "${CONFIGS[@]}"; do
  read -r config prefix <<<"${entry}"
  for seed in 0 1 2; do
    rm -rf "${prefix}_seed${seed}"
    PYTHONPATH=src python3 -m perturbshift_uq.cli real-smoke "${config}" \
      --seed "${seed}" --output-dir "${prefix}_seed${seed}"
  done
done

rm -rf reports/real_papalexi_capacity_summary
PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_papalexi_capacity_rank1_seed0 reports/real_papalexi_capacity_rank1_seed1 reports/real_papalexi_capacity_rank1_seed2 \
  reports/real_papalexi_capacity_rank2_seed0 reports/real_papalexi_capacity_rank2_seed1 reports/real_papalexi_capacity_rank2_seed2 \
  reports/real_papalexi_capacity_rank4_seed0 reports/real_papalexi_capacity_rank4_seed1 reports/real_papalexi_capacity_rank4_seed2 \
  --output-dir reports/real_papalexi_capacity_summary

echo "real Papalexi capacity matrix complete; outputs=reports/real_papalexi_capacity_summary"
