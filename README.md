# PerturbShift-UQ

PerturbShift-UQ is an auditable research platform for out-of-distribution single-cell perturbation-response prediction. Its first phase predicts control-subtracted pseudobulk gene-expression deltas, compares strong simple baselines with context-conditioned residual models, and evaluates calibrated uncertainty and abstention under frozen OOD splits.

## Status

Implementation is in progress. A bounded public-data CPU smoke run has been executed on one registered scPerturb AnnData file and is recorded in `reports/technical_report.md` with run manifests. This is exploratory engineering evidence only; it is not a leave-study, leave-donor, leave-cell-type, or multi-study external-generalization result.

## Development commands

```bash
python3 -m pip install -e '.[dev]'
python3 -m pytest -q
python3 -m ruff check src tests
python3 -m mypy src
python3 -m perturbshift_uq.cli dataset validate --registry-dir configs/datasets
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/<dataset>.json
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_smoke.json --output-dir reports/smoke
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 0 --output-dir reports/real_schraivogel_chr11_seed0
./scripts/run_synthetic_seeds.sh
```

The synthetic CPU smoke command and its three-seed wrapper were executed on 2026-07-16. They are engineering tests, not real-data benchmarks; see `reports/technical_report.md`.

The registered real-data smoke run was executed for seeds 0, 1, and 2 on 2026-07-16:

```bash
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 0 --output-dir reports/real_schraivogel_chr11_seed0
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 1 --output-dir reports/real_schraivogel_chr11_seed1
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 2 --output-dir reports/real_schraivogel_chr11_seed2
python3 -m perturbshift_uq.cli report reports/real_schraivogel_chr11_seed0 reports/real_schraivogel_chr11_seed1 reports/real_schraivogel_chr11_seed2 --output-dir reports
```

`Dockerfile` defines the release container. Docker is not installed on the audited host, so its build remains unverified.

## Data policy

Raw data, large matrices, checkpoints, and credentials are ignored by Git. Datasets must be registered with provenance, licence, checksum, expected size, experimental metadata, and access restrictions before use. `dataset fetch` resumes interrupted HTTPS transfers and only promotes a file after exact size and SHA-256 verification. The current public-data registry contains the small Schraivogel/Steinmetz chromosome 11 TAP-seq smoke file from Zenodo record 10044268; the cached `.h5ad` is not committed.
