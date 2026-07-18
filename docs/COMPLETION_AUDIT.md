# Completion Audit

This is a current-state audit of the PerturbShift-UQ goal. A requirement is marked complete only when a repository artifact or actual command output supports it; unavailable hardware or unrun experiments remain open.

| Requirement | Evidence | Status |
|---|---|---|
| Canonical data contract, registry, provenance, checksum cache, fixture | `src/perturbshift_uq/data`, `configs/datasets/`, `tests/test_data.py`, `reports/release_audit.json` | Complete |
| Current environment audit | `scripts/environment_audit.py`, `reports/environment_audit.json`, `docs/ENVIRONMENT_AUDIT.md` | Complete for local snapshot; CUDA/container status remains environment-dependent |
| Eight OOD protocols (including laboratory-held-out) and both context policies | `src/perturbshift_uq/splits.py`, `src/perturbshift_uq/ood_audit.py`, `/tmp/perturbshift_split_audit_lab` run | Complete for split infrastructure; real laboratory evidence remains metadata-limited |
| Hard-fail leakage checks | `src/perturbshift_uq/leakage.py`, `tests/test_splits.py`, capability audit manifests | Complete |
| Required strong baselines | `src/perturbshift_uq/baselines.py`, `tests/test_baselines.py`, aggregate benchmark CSVs | Complete |
| Context-conditioned residual model with optional GRN | `src/perturbshift_uq/models.py`, `configs/grn/`, real TRRUST and synthetic artifacts | Complete, exploratory GRN only |
| Optional distributional headroom bridge | `src/perturbshift_uq/pgaa_bridge.py`, `tests/test_pgaa_bridge.py` | Complete as an optional adapter; PGAA dependency and broad distributional evaluation remain external/optional |
| Epistemic/residual uncertainty, conformal intervals, abstention | `src/perturbshift_uq/uncertainty.py`, calibration/selective-risk CSVs | Complete, bounded validation |
| Unified reports and manifests | `src/perturbshift_uq/reporting.py`, `reports/all_registered_single_study_summary/`, `reports/technical_report.md` | Complete |
| Dataset-macro paired bootstrap and heterogeneity summary | `src/perturbshift_uq/statistics.py`, `scripts/summarize_hierarchical_results.py`, `reports/all_registered_single_study_summary/hierarchical_paired_bootstrap.csv`, `reports/all_registered_single_study_summary/dataset_selection_sensitivity.csv` | Complete for registered single-study smoke aggregate, including fixed full/leave-one-dataset-out sensitivity; sparse slices remain explicitly underpowered |
| Real public-data smoke and independent study checks | Six registered files, SciPlex3 and Datlinger/Bock 2021 leave-study/cell-type/drug artifacts, and `reports/real_ood_audit_sciplex3/` | Complete, exploratory only |
| Multi-dataset capability audit including laboratory-held-out | `reports/real_ood_audit_four/`, `reports/real_ood_audit_five/`, and refreshed manifests | Complete as capability/leakage audit; unsupported strata have no predictive metrics |
| Predictive perturbation-family OOD smoke | `reports/real_ood_family_chr11_summary/`, `reports/real_ood_family_chr11_unavail_summary/`, `PLAN.md` M8 record | Complete for one supported family, negative exploratory result |
| Predictive joint new-context/new-perturbation smoke | `reports/real_ood_joint_thp1_etv7_summary/`, `reports/real_ood_joint_thp1_etv7_unavail_summary/`, `PLAN.md` M8 record | Complete for one supported pair, two units per seed, negative exploratory result |
| Three-seed real GRN and capacity ablations | `reports/real_papalexi_trrust_clean_summary/`, `reports/real_papalexi_capacity_summary/` | Complete, exploratory only |
| Package, wheel, CLI, tests, lint, type checks | `pyproject.toml`, `requirements.lock`, `scripts/release_audit.py`, `reports/release_audit.json`, latest temporary three-seed CPU smoke/report chain | Complete |
| Remote CI definition | `.github/workflows/ci.yml` | Defined but not executed in this environment; remote status remains unverified |
| Container build/runtime | `Dockerfile` input audit; no local container engine | Pending external runtime |
| GPU execution | Optional Torch backend, CPU test, and `configs/synthetic_torch_mps_smoke.json` MPS smoke | Apple MPS verified locally; CUDA remains pending hardware |
| Donor/laboratory/platform-wide external validation | Metadata/capability audit identifies unsupported strata | Pending data |
| Cell-level distribution prediction | Explicit first-phase non-goal in `PLAN.md` | Deferred by scope |

The project must not be declared scientifically successful merely because the infrastructure rows pass. Current real-data evidence is exploratory and includes repeated failures to beat no-change; those negative results are retained in the technical report.
