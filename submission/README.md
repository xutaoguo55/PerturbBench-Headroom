# PerturbBench-Headroom — Submission Package

Target: Cell Reports Methods (Resource article)
Date: 2026-07-18

## Contents

```
submission/
├── CRM_MANUSCRIPT.md              # Manuscript (Cell Reports Methods format)
├── COVER_LETTER.md                # Cover letter
│
├── figure1_headroom_vs_overreach.tiff
├── figure2_headroom_distribution.tiff
├── figure3_decision_utility.tiff
├── figure4_calibration.tiff
│
├── combined_headroom_six_datasets_final.tsv   # 58 perturbations, all evidence
├── norman2019_headroom_2000perms.tsv          # Norman 2019 per-target detail
├── replogle2022_headroom_2000perms.tsv        # Replogle 2022 per-target detail
├── ahlmann_eltze_reproduction.csv             # Leave-perturbation-out results
├── ahlmann_eltze_stratification.csv          # Headroom-stratified summary
├── gene_ranking_results.csv                   # Gene ranking AUROC/AP
├── headroom_stratification_table.csv          # Full 5-stratum table
│
├── pgaa_bridge.py                  # Core PGAA × PerturbShift-UQ bridge module
├── test_pgaa_bridge.py             # Unit tests (7 tests)
│
├── reproduce_ahlmann_eltze.py      # Reproduces Ahlmann-Eltze benchmark
├── full_foundation_model_analysis.py # Extracts all 17-model predictions
│
└── README.md                       # This file
```

## Reproducibility

```bash
# Install
pip install perturbshift-uq

# Run tests
python -m pytest test_pgaa_bridge.py -q

# Reproduce Ahlmann-Eltze benchmark
python reproduce_ahlmann_eltze.py

# Full foundation model analysis (requires R and 5.9GB Zenodo download)
python full_foundation_model_analysis.py
```

## Data sources

- scPerturb: Zenodo 10044268, 13350497 (CC-BY-4.0)
- Ahlmann-Eltze benchmark: Zenodo 16092690 (MIT)
- Norman 2019 h5ad: available from authors upon request

## Contact

Xutao Guo, guoxutao@smu.edu.cn
