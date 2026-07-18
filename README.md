# PerturbShift-UQ

PerturbShift-UQ is an auditable research platform for out-of-distribution single-cell perturbation-response prediction. Its first phase predicts control-subtracted pseudobulk gene-expression deltas, compares strong simple baselines with context-conditioned residual models, and evaluates calibrated uncertainty and abstention under frozen OOD splits.

## Status

Implementation is in progress. Bounded public-data CPU smoke runs have been executed on six registered scPerturb/Zenodo AnnData files and are recorded in `reports/technical_report.md` with run manifests. Four-/five-dataset leave-study-out, the new Datlinger/Bock 2021 held-study direction, bounded leave-cell-type-out, perturbation-family/joint OOD, and one-unit PC9 drug-combination smokes have also run. These are exploratory engineering evidence only; they are not donor, laboratory, platform, cross-species, broad-combination, or confirmatory external-generalization results.

## Development commands

```bash
python3 -m pip install -e '.[dev]'
python3 -m pytest -q
python3 -m ruff check src tests scripts
python3 -m mypy src
python3 scripts/release_audit.py
python3 scripts/environment_audit.py --output reports/environment_audit.json
python3 -m pip install -e '.[gpu]'  # optional Torch backend; CUDA is not required for CPU tests
python3 -m perturbshift_uq.cli dataset validate --registry-dir configs/datasets
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/<dataset>.json
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/sciplex3_a549.json
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_smoke.json --output-dir reports/smoke
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_grn_smoke.json --output-dir reports/smoke_grn
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_torch_cpu_smoke.json --output-dir /tmp/perturbshift_torch_smoke
python3 -m perturbshift_uq.cli smoke --config configs/synthetic_torch_mps_smoke.json --output-dir /tmp/perturbshift_torch_mps_smoke  # Apple MPS only
python3 -m perturbshift_uq.cli split-audit --output-dir reports/split_audit
python3 -m perturbshift_uq.cli real-ood-audit --max-common-genes 78 --output-dir reports/real_ood_audit configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 0 --output-dir reports/real_schraivogel_chr11_seed0
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 0 --output-dir reports/real_datlinger_bock_2017_seed0
python3 -m perturbshift_uq.cli real-smoke configs/aissa_benevolenskaya_2021_smoke.json --seed 0 --output-dir reports/real_aissa_seed0
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_schraivogel_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-ood-smoke --protocol leave-cell-type-out --held-out-value 'T cells' --max-common-genes 78 --output-dir reports/real_ood_celltype_tcells configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json
./scripts/run_synthetic_seeds.sh
./scripts/run_synthetic_ablation_matrix.sh
./scripts/run_real_celltype_ood_matrix.sh  # requires the registered files in data/cache
./scripts/run_real_papalexi_leave_study_matrix.sh  # requires the three registered files in data/cache
./scripts/run_real_papalexi_capacity_matrix.sh  # matched real-data capacity matrix
./scripts/run_real_ood_extended_matrix.sh  # family and joint OOD matrices, three CPU seeds
./scripts/run_real_sciplex3_matrix.sh  # independent SciPlex3 single-study and leave-study matrix
PYTHONPATH=src python3 scripts/summarize_hierarchical_results.py \
  reports/all_registered_single_study_summary/benchmark_results.csv \
  reports/all_registered_single_study_summary  # frozen dataset-macro paired bootstrap
PYTHONPATH=src python3 scripts/summarize_dataset_selection.py \
  reports/all_registered_single_study_summary/benchmark_results.csv \
  reports/all_registered_single_study_summary  # fixed full/leave-one-dataset-out sensitivity
```

`split-audit` writes the deterministic synthetic OOD/context matrix, its machine-readable audit checks, and a revision/seed manifest.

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

The reverse bounded leave-study-out smoke with `DatlingerBock2017` held out was also executed for seeds 0, 1, and 2 in both access modes:

```bash
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_datlinger_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --output-dir reports/real_leave_study_datlinger_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --output-dir reports/real_leave_study_datlinger_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --context-mode context-unavailable --output-dir reports/real_leave_study_datlinger_unavailable_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --context-mode context-unavailable --output-dir reports/real_leave_study_datlinger_unavailable_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --context-mode context-unavailable --output-dir reports/real_leave_study_datlinger_unavailable_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017
python3 -m perturbshift_uq.cli report reports/real_leave_study_datlinger_seed0 reports/real_leave_study_datlinger_seed1 reports/real_leave_study_datlinger_seed2 --output-dir reports/leave_study_datlinger_smoke_summary
python3 -m perturbshift_uq.cli report reports/real_leave_study_datlinger_unavailable_seed0 reports/real_leave_study_datlinger_unavailable_seed1 reports/real_leave_study_datlinger_unavailable_seed2 --output-dir reports/leave_study_datlinger_unavailable_smoke_summary
```

All bounded leave-study smoke results are negative exploratory results. With `SchraivogelSteinmetz2020` held out, the residual model was worse than all simple baselines in context-available mode and remained worse than no-change in context-unavailable mode. With `DatlingerBock2017` held out, context residual mean RMSE was 0.279184 in both modes, while no-change mean RMSE was 0.215933; abstention retained all test units and did not reduce risk. See `reports/leave_study_smoke_summary/benchmark_report.md`, `reports/leave_study_unavailable_smoke_summary/benchmark_report.md`, `reports/leave_study_datlinger_smoke_summary/benchmark_report.md`, and `reports/leave_study_datlinger_unavailable_smoke_summary/benchmark_report.md`.

`Dockerfile` defines the release container. Docker is not installed on the audited host, so its build remains unverified.

The optional `src/perturbshift_uq/pgaa_bridge.py` adapter converts a validated perturbation dataset into PGAA-W/PGAA-H inputs and preserves textual perturbation/target labels in headroom summaries. PGAA is not a core dependency; bridge-contract tests run without it, while PGAA statistical runs require an explicitly installed external PGAA package.

`DatlingerBock2021_TCR_CRISPR` is an independently registered 33.6 MB Jurkat CRISPR file with explicit sample and stimulation-context labels. Its donor and laboratory fields are constant/unreported, so it is used only for bounded perturbation and study smoke checks.

The five-file Datlinger/Bock 2021 leave-study matrix can be reproduced for both access policies with `scripts/run_real_datlinger2021_leave_study_matrix.sh`. In the executed context-unavailable matrix (three seeds, 64 common genes, 96 units per seed), context residual RMSE was 0.094193 versus 0.058897 for no-change; the validation-only null guard fell back exactly to no-change. This is retained as negative exploratory evidence in `reports/leave_study_datlinger2021_unavailable_summary/`.

`scripts/release_audit.py` writes a machine-readable release audit. It verifies required files, tracked-file size policy, local quality checks for `src`, `tests`, and `scripts`, dataset manifests, a no-dependency wheel build, temporary target installation, and CLI help. When Docker or Podman is available, it additionally builds the image and runs the synthetic smoke inside it; otherwise container status remains explicitly pending.

The package assembly was checked by building a no-dependency wheel and importing the CLI from a temporary installation target. The wheel check does not replace a full dependency or container build.

The optional `TorchContextResidualModel` mirrors the sklearn model contract and supports `device="cpu"`, `device="cuda"`, `device="mps"`, or `device="auto"`. CPU and Apple MPS contract/smoke runs are verified in the current environment; CUDA remains unverified.

Residual capacity is configuration-driven. The default synthetic smoke uses `model_rank: 2` and `ensemble_size: 3`; `configs/synthetic_capacity_rank1.json` and `configs/synthetic_capacity_rank4.json` provide two executed synthetic capacity checks. Their aggregate is written to `reports/synthetic_capacity_summary/` when the commands are rerun. These are engineering checks only, not real-data ablation evidence.

The registered Papalexi/Satija real-data capacity matrix is reproducible with `./scripts/run_real_papalexi_capacity_matrix.sh`. It runs rank 1/ensemble 1, rank 2/ensemble 3, and rank 4/ensemble 5 for seeds 0--2 and writes `reports/real_papalexi_capacity_summary/`; this is a bounded exploratory one-cell-line diagnostic, not a general capacity claim.

Smoke reports also include `null_guarded_residual`. Its fallback threshold is learned from calibration units only: residual use requires at least 5% relative RMSE gain over no-change in at least 50% of calibration units, and each test OOD score must be supported; otherwise the prediction is no-change. The leave-study reruns exactly matched no-change and did not improve mean RMSE, so this is an auditable fallback with a negative result, not evidence of method improvement. `benchmark_macro_summary.csv` preserves RMSE macro units by dataset, study, context, perturbation, and model. `null_dominance_results.csv` reports whether no-change is already oracle-best per benchmark unit, `headroom_strata_summary.csv` separates null-dominated, near-null, and response-headroom regimes, and `headroom_decision_summary.csv` scores prediction-vs-null decisions without rewarding tiny near-null gains.

Documentation entry points:

- `docs/BENCHMARK_PROTOCOL.md`
- `docs/DATASETS.md`
- `docs/DATA_CONTRACT.md`
- `docs/METHOD_RECHARTER.md`
- `docs/MODEL_CARD.md`
- `docs/RESPONSE_HEADROOM_DISCOVERY_PROTOCOL.md`
- `docs/COMPLETION_AUDIT.md`
- `LIMITATIONS.md`
- `REPRODUCIBILITY_CHECKLIST.md`

The unexecuted remote CI definition is `.github/workflows/ci.yml`. It repeats the CPU-only quality, three-seed smoke/report, and complete split-audit chain without downloading real datasets; its status must come from the CI provider, not from local documentation.

## Data policy

Raw data, large matrices, checkpoints, and credentials are ignored by Git. Datasets must be registered with provenance, licence, checksum, expected size, experimental metadata, and access restrictions before use. `dataset fetch` resumes interrupted HTTPS transfers and only promotes a file after exact size and SHA-256 verification. The current public-data registry contains small Schraivogel/Steinmetz, Datlinger/Bock, Papalexi/Satija, and Aissa/Benevolenskaya smoke files from Zenodo record 10044268; cached `.h5ad` files are not committed.
