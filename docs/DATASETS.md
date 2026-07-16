# Dataset Registry and Smoke Data

This document records the currently registered public-data smoke inputs and rejected candidates. It is not a claim that the project has completed external generalization benchmarking.

## Data Policy

- Raw `.h5ad` files are cached under `data/cache/` and are ignored by Git.
- A dataset must have a manifest under `configs/datasets/` before it is used by a benchmark command.
- Each manifest records source URL, accession, license, expected size, SHA-256 checksum, provenance fields, QC rules, and allowed split fields.
- `python3 -m perturbshift_uq.cli dataset fetch <manifest>` is the required path for cache promotion because it verifies expected size and SHA-256.
- Any candidate rejected during audit remains documented rather than silently disappearing.

## Registered Smoke Datasets

| Dataset | Manifest | Smoke config | Size | SHA-256 | Allowed claim |
|---|---|---|---:|---|---|
| `SchraivogelSteinmetz2020_TAP_SCREEN_chr11` | `configs/datasets/schraivogel_chr11.json` | `configs/schraivogel_chr11_smoke.json` | 21,815,981 bytes | `3fa86ab3ff23232da931e8adebb38c985c906982b8a84e83ddba96557c14cd61` | Single-study leave-perturbation-out smoke; with Datlinger/Bock, bounded leave-study-out smoke over 78 shared genes |
| `DatlingerBock2017_TCR_CRISPR` | `configs/datasets/datlinger_bock_2017.json` | `configs/datlinger_bock_2017_smoke.json` | 39,085,166 bytes | `2ee8b95ef1b2567ce5cbf83fc3a20bf4318f32dc007e1228f064fe428125f7da` | Single-study leave-perturbation-out smoke; with Schraivogel, bounded leave-study-out smoke over 78 shared genes |
| `PapalexiSatija2021_eccite_arrayed_RNA` | `configs/datasets/papalexi_satija_2021_eccite_arrayed_rna.json` | `configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json` | 52,339,395 bytes | `7f8b06d92955940c453b7bec5dec879d64c1b2e2667aa5b6f7bb4bbc6665d976` | Bounded THP-1 leave-perturbation-out smoke; held-study matrix over 64 common genes; no donor/time/dose/laboratory claim |
| `AissaBenevolenskaya2021_PC9_drug` | `configs/datasets/aissa_benevolenskaya_2021.json` | `configs/aissa_benevolenskaya_2021_smoke.json` | 45,919,115 bytes | `b15a47195aae031dfcba94c6f7f080f1d7e5c69d46b070d49132ee2a1bb8bb99` | Bounded PC9 drug/combination smoke; one held combination unit per seed; no cell-type/donor/replicate claim |
| `SciPlex3_A549_drug` | `configs/datasets/sciplex3_a549.json` | `configs/sciplex3_a549_smoke.json` | 413,658,493 bytes decompressed | `fee952c80b1d09db39872bfce919a467526b08a7e2d455c17653f7993f312c79` | Independent Zenodo drug screen; two replicate labels and dose/plate/time fields; bounded leave-study-out only, no donor claim |
| `DatlingerBock2021_TCR_CRISPR` | `configs/datasets/datlinger_bock_2021.json` | `configs/datlinger_bock_2021_smoke.json` | 33,600,780 bytes | `9f8c35058d71442a904391dabf6574bbb24ae31ed00cef5d4e4ed498828f3592` | Independent Jurkat CRISPR screen with 384 sample labels and stimulated/unstimulated contexts; no donor/laboratory claim |

The first five registered files are from Zenodo record 10044268 under CC-BY-4.0, the sixth Datlinger/Bock 2021 file is from the same record, and the SciPlex3 file is from Zenodo record 14638780 under CC-BY-4.0. The historical five-dataset SciPlex3 held-study matrix uses 20 sorted common genes because the deposited gene identifier namespaces overlap sparsely; the newer Datlinger/Bock 2021 held-study smoke uses a separate 64-gene matrix. These files are useful for engineering smoke tests, but they do not establish donor, laboratory, cross-platform, or confirmatory broad external generalization. The PC9 file has empty cell-type and replicate metadata and is restricted to a one-unit-per-seed exploratory combination smoke. SciPlex3 has informative replicate, dose, and plate fields but no donor field.

## Rejected Candidates

| Candidate | Audit result | Decision |
|---|---|---|
| `AdamsonWeissman2016_GSM2406675_10X001.h5ad` | Downloaded candidate matched Zenodo MD5 and had SHA-256 `119e3c1cf7dede4e13f887b86f9bcd797a9dc29213ee57d36aa80012d93f1c1c`, but only 10 `nperts == 0` cells had missing perturbation labels and 6 cells had `*`. | Not registered. Treating these sparse ambiguous labels as controls would make smoke semantics fragile. |

## Verified Commands

```bash
python3 -m perturbshift_uq.cli dataset validate --registry-dir configs/datasets
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/schraivogel_chr11.json
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/datlinger_bock_2017.json
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/papalexi_satija_2021_eccite_arrayed_rna.json
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/aissa_benevolenskaya_2021.json
python3 -m perturbshift_uq.cli dataset fetch configs/datasets/sciplex3_a549.json
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 0 --output-dir reports/real_schraivogel_chr11_seed0
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 1 --output-dir reports/real_schraivogel_chr11_seed1
python3 -m perturbshift_uq.cli real-smoke configs/schraivogel_chr11_smoke.json --seed 2 --output-dir reports/real_schraivogel_chr11_seed2
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 0 --output-dir reports/real_datlinger_bock_2017_seed0
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 1 --output-dir reports/real_datlinger_bock_2017_seed1
python3 -m perturbshift_uq.cli real-smoke configs/datlinger_bock_2017_smoke.json --seed 2 --output-dir reports/real_datlinger_bock_2017_seed2
python3 -m perturbshift_uq.cli report reports/real_schraivogel_chr11_seed0 reports/real_schraivogel_chr11_seed1 reports/real_schraivogel_chr11_seed2 reports/real_datlinger_bock_2017_seed0 reports/real_datlinger_bock_2017_seed1 reports/real_datlinger_bock_2017_seed2 --output-dir reports
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_schraivogel_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --output-dir reports/real_leave_study_schraivogel_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --output-dir reports/real_leave_study_schraivogel_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_seed0 reports/real_leave_study_schraivogel_seed1 reports/real_leave_study_schraivogel_seed2 --output-dir reports/leave_study_smoke_summary
python3 -m perturbshift_uq.cli real-ood-smoke --protocol leave-cell-type-out --held-out-value 'T cells' --max-common-genes 78 --output-dir reports/real_ood_celltype_tcells configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_unavailable_seed0 reports/real_leave_study_schraivogel_unavailable_seed1 reports/real_leave_study_schraivogel_unavailable_seed2 --output-dir reports/leave_study_unavailable_smoke_summary
./scripts/run_real_papalexi_leave_study_matrix.sh
./scripts/run_real_papalexi_capacity_matrix.sh
./scripts/run_real_ood_extended_matrix.sh
./scripts/run_real_sciplex3_matrix.sh
```

The generated root-level report artifacts, `reports/leave_study_smoke_summary/`, and `reports/leave_study_unavailable_smoke_summary/` artifacts are committed because they are small machine-readable evidence. Per-run directories and raw AnnData caches remain ignored.

## OOD Capability Audit

The capability audit checks which held-out values can form a non-empty split in the registered files without fitting a model:

```bash
python3 -m perturbshift_uq.cli real-ood-audit --max-common-genes 64 --output-dir reports/real_ood_audit_four configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json configs/aissa_benevolenskaya_2021_smoke.json
python3 -m perturbshift_uq.cli real-ood-audit --max-common-genes 20 --output-dir reports/real_ood_audit_five configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json configs/papalexi_satija_2021_eccite_arrayed_rna_smoke.json configs/aissa_benevolenskaya_2021_smoke.json configs/sciplex3_a549_smoke.json
```

The audit writes `ood_capability.csv`, `ood_capability.json`, and a revision/seed manifest. After adding laboratory-held-out, the refreshed four-dataset cached-data run contains 208 rows (106 split/prediction-supported, 98 prediction-unsupported, 4 split-pending); the complete five-dataset run contains 230 rows (122 split/prediction-supported, 106 prediction-unsupported, 2 split-pending). These are data-capability and leakage findings, not model results, and do not replace a frozen predictive benchmark.
