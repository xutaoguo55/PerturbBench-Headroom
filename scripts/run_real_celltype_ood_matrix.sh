#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

SEEDS=(0 1 2)
for seed in "${SEEDS[@]}"; do
  for mode in context-available context-unavailable; do
    output="reports/real_ood_celltype_tcells_${mode//-/_}_seed${seed}"
    rm -rf "$output"
    PYTHONPATH=src python3 -m perturbshift_uq.cli real-ood-smoke \
      --protocol leave-cell-type-out \
      --held-out-value 'T cells' \
      --context-mode "$mode" \
      --max-common-genes 78 \
      --seed "$seed" \
      --output-dir "$output" \
      configs/schraivogel_chr11_smoke.json \
      configs/datlinger_bock_2017_smoke.json
  done
done

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_ood_celltype_tcells_context_available_seed0 \
  reports/real_ood_celltype_tcells_context_available_seed1 \
  reports/real_ood_celltype_tcells_context_available_seed2 \
  --output-dir reports/real_ood_celltype_summary

PYTHONPATH=src python3 -m perturbshift_uq.cli report \
  reports/real_ood_celltype_tcells_context_unavailable_seed0 \
  reports/real_ood_celltype_tcells_context_unavailable_seed1 \
  reports/real_ood_celltype_tcells_context_unavailable_seed2 \
  --output-dir reports/real_ood_celltype_unavailable_summary
