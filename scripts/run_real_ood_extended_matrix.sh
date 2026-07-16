#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

CONFIGS=(
  configs/schraivogel_chr11_smoke.json
  configs/datlinger_bock_2017_smoke.json
  configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json
  configs/aissa_benevolenskaya_2021_smoke.json
)
SEEDS=(0 1 2)

for seed in "${SEEDS[@]}"; do
  for mode in context-available context-unavailable; do
    family_output="reports/real_ood_family_chr11_${mode//-/_}_seed${seed}"
    rm -rf "$family_output"
    PYTHONPATH=src python3 -m perturbshift_uq.cli real-ood-smoke \
      --protocol leave-perturbation-family-out \
      --held-out-value 'CRISPR-chromosome-11' \
      --context-mode "$mode" --max-common-genes 64 --seed "$seed" \
      --output-dir "$family_output" "${CONFIGS[@]}"

    joint_output="reports/real_ood_joint_thp1_etv7_${mode//-/_}_seed${seed}"
    rm -rf "$joint_output"
    PYTHONPATH=src python3 -m perturbshift_uq.cli real-ood-smoke \
      --protocol new-context-new-perturbation \
      --held-out-value 'THP-1|acute-monocytic-leukemia|CRISPR::ETV7' \
      --context-mode "$mode" --max-common-genes 64 --seed "$seed" \
      --output-dir "$joint_output" "${CONFIGS[@]}"
  done
done

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_ood_family_chr11_context_available_seed0 \
  reports/real_ood_family_chr11_context_available_seed1 \
  reports/real_ood_family_chr11_context_available_seed2 \
  --output-dir reports/real_ood_family_chr11_summary

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_ood_family_chr11_context_unavailable_seed0 \
  reports/real_ood_family_chr11_context_unavailable_seed1 \
  reports/real_ood_family_chr11_context_unavailable_seed2 \
  --output-dir reports/real_ood_family_chr11_unavail_summary

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_ood_joint_thp1_etv7_context_available_seed0 \
  reports/real_ood_joint_thp1_etv7_context_available_seed1 \
  reports/real_ood_joint_thp1_etv7_context_available_seed2 \
  --output-dir reports/real_ood_joint_thp1_etv7_summary

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_ood_joint_thp1_etv7_context_unavailable_seed0 \
  reports/real_ood_joint_thp1_etv7_context_unavailable_seed1 \
  reports/real_ood_joint_thp1_etv7_context_unavailable_seed2 \
  --output-dir reports/real_ood_joint_thp1_etv7_unavail_summary
