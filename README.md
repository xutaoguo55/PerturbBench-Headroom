# PerturbShift-UQ

PerturbShift-UQ is an auditable research platform for out-of-distribution single-cell perturbation-response prediction. Its first phase predicts control-subtracted pseudobulk gene-expression deltas, compares strong simple baselines with context-conditioned residual models, and evaluates calibrated uncertainty and abstention under frozen OOD splits.

## Status

Implementation is in progress. Bounded public-data CPU smoke runs have been executed on two registered scPerturb AnnData files and are recorded in `reports/technical_report.md` with run manifests. Narrow two-dataset leave-study-out smoke runs have also been executed with `SchraivogelSteinmetz2020` held out over the 78 shared genes under both `context-available` and `context-unavailable`. These are exploratory engineering evidence only; they are not leave-donor, leave-cell-type, laboratory, platform, drug, combination, or confirmatory external-generalization results.

## Development commands

```bash
python3 -m pip install -e '.[dev]'
python3 -m pytest -q
python3 -m ruff check src tests
python3 -m mypy src
python3 -m perturbshift_uq.cli dataset validate --registry-dir configs/datasets
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/<dataset>.json
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_smoke.json --output-dir reports/smoke
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_grn_smoke.json --output-dir reports/smoke_grn
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 0 --output-dir reports/real_schraivogel_chr11_seed0
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 0 --output-dir reports/real_datlinger_bock_2017_seed0
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_schraivogel_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
./scripts/run_synthetic_seeds.sh
```

The synthetic CPU smoke command and its three-seed wrapper were executed on 2026-07-16. They are engineering tests, not real-data benchmarks; see `reports/technical_report.md`.

The synthetic GRN-prior smoke command was also executed on 2026-07-16. It validates optional edge-list loading, mapped/unmapped edge accounting, provenance recording, and model wiring only. It is not a real GRN ablation or biological result.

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

The bounded leave-study-out smoke was executed for seeds 0, 1, and 2 on 2026-07-16:

```bash
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_schraivogel_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --output-dir reports/real_leave_study_schraivogel_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --output-dir reports/real_leave_study_schraivogel_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_seed0 reports/real_leave_study_schraivogel_seed1 reports/real_leave_study_schraivogel_seed2 --output-dir reports/leave_study_smoke_summary
```

The bounded context-unavailable leave-study-out smoke was executed for seeds 0, 1, and 2 on 2026-07-16:

```bash
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_unavailable_seed0 reports/real_leave_study_schraivogel_unavailable_seed1 reports/real_leave_study_schraivogel_unavailable_seed2 --output-dir reports/leave_study_unavailable_smoke_summary
```

Both leave-study smoke modes are negative exploratory results. In context-available mode, the residual model was worse than all simple baselines and 90% conformal intervals under-covered. In context-unavailable mode, the residual model effectively tied global/context mean, remained worse than no-change, and abstention did not reduce risk. See `reports/leave_study_smoke_summary/benchmark_report.md` and `reports/leave_study_unavailable_smoke_summary/benchmark_report.md`.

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
