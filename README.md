# PerturbShift-UQ

PerturbShift-UQ is an auditable research platform for out-of-distribution single-cell perturbation-response prediction. Its first phase predicts control-subtracted pseudobulk gene-expression deltas, compares strong simple baselines with context-conditioned residual models, and evaluates calibrated uncertainty and abstention under frozen OOD splits.

## Status

Implementation is in progress. Bounded public-data CPU smoke runs have been executed on two registered scPerturb AnnData files and are recorded in `reports/technical_report.md` with run manifests. These are exploratory engineering evidence only; they are not leave-study, leave-donor, leave-cell-type, or confirmatory external-generalization results.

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
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 0 --output-dir reports/real_datlinger_bock_2017_seed0
./scripts/run_synthetic_seeds.sh
```

The synthetic CPU smoke command and its three-seed wrapper were executed on 2026-07-16. They are engineering tests, not real-data benchmarks; see `reports/technical_report.md`.

The registered real-data smoke run was executed for seeds 0, 1, and 2 on 2026-07-16:

```bash
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 0 --output-dir reports/real_schraivogel_chr11_seed0
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 1 --output-dir reports/real_schraivogel_chr11_seed1
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 2 --output-dir reports/real_schraivogel_chr11_seed2
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 0 --output-dir reports/real_datlinger_bock_2017_seed0
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 1 --output-dir reports/real_datlinger_bock_2017_seed1
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 2 --output-dir reports/real_datlinger_bock_2017_seed2
python3 -m perturbshift_uq.cli report reports/real_schraivogel_chr11_seed0 reports/real_schraivogel_chr11_seed1 reports/real_schraivogel_chr11_seed2 reports/real_datlinger_bock_2017_seed0 reports/real_datlinger_bock_2017_seed1 reports/real_datlinger_bock_2017_seed2 --output-dir reports
```

`Dockerfile` defines the release container. Docker is not installed on the audited host, so its build remains unverified.

Documentation entry points:

- `docs/BENCHMARK_PROTOCOL.md`
- `docs/DATASETS.md`
- `docs/DATA_CONTRACT.md`
- `docs/MODEL_CARD.md`
- `LIMITATIONS.md`
- `REPRODUCIBILITY_CHECKLIST.md`

## Data policy

Raw data, large matrices, checkpoints, and credentials are ignored by Git. Datasets must be registered with provenance, licence, checksum, expected size, experimental metadata, and access restrictions before use. `dataset fetch` resumes interrupted HTTPS transfers and only promotes a file after exact size and SHA-256 verification. The current public-data registry contains small Schraivogel/Steinmetz and Datlinger/Bock smoke files from Zenodo record 10044268; cached `.h5ad` files are not committed.
