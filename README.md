# PerturbBench-SAS

**Signal adequacy audit for single-cell perturbation-response benchmarks.**

A calibrated, model-independent diagnostic that quantifies whether held-out test perturbations carry sufficient transcriptional signal to support meaningful model evaluation.

## Installation

```bash
git clone https://github.com/xutaoguo55/PerturbBench-Headroom.git
cd PerturbBench-Headroom
pip install -e .
```

## Quick Start

```python
from perturbshift_uq.pgaa_bridge import extract_pgaa_inputs, run_pgaa

inputs = extract_pgaa_inputs(dataset, perturbation="CEBPE", target_gene="CEBPE")
result = run_pgaa(inputs, run_s1=True, run_s2=True, n_perms_s1=2000)
```

## Contents

```
├── src/perturbshift_uq/       # Python package
│   └── pgaa_bridge.py         # Core bridge module (PGAA × PerturbShift-UQ)
├── tests/                     # Unit tests (78 total)
├── scripts/                   # Reproducibility scripts
├── evidence/                  # Key evidence tables
├── figures_headroom_v2/       # Publication figures (300dpi TIFF)
└── manuscript/                # Manuscript
```

## Tests

```bash
python -m pytest -q  # 78 tests
```

## Data

SAS scores reference public datasets from scPerturb (Zenodo 10044268, 13350497, CC-BY-4.0). Foundation model predictions are from Ahlmann-Eltze et al. (Zenodo 16092690, MIT).

## License

MIT
