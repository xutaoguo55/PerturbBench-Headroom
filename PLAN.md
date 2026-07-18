# PerturbShift-UQ Execution Plan

## Scope

The first release is an auditable pseudobulk/perturbation-context platform. It does not claim experimental results or implement a large generative foundation model. The prediction target is a matched control-subtracted gene-level delta.

## Decision Log

| Date | Decision | Rationale |
|---|---|---|
| 2026-07-16 | Created a new repository at `/Users/guoxutao/PerturbShift-UQ`. | The requested repository, README, PLAN.md, source, configuration, and tests were absent from the current workspace. This is a conservative adjustment to the original plan, not a reuse of unrelated projects. |
| 2026-07-16 | Python 3.9 compatibility is required for the initial implementation. | This is the available interpreter. Dependencies and syntax must remain compatible until an environment upgrade is explicitly approved. |
| 2026-07-16 | Initial real-data work is limited to a small registered smoke configuration. | The host has approximately 20 GiB free disk and no dataset has yet been approved or registered. |
| 2026-07-16 | Identified scPerturb/sc-pert as candidate catalogues, but did not register or download a dataset. | The catalogues describe harmonized AnnData and perturbation annotations, but file-specific checksum, expected size, and source-data reuse licence still require verification. |
| 2026-07-16 | Added a generic resumable HTTPS fetcher behind strict registry validation. | M7 requires a reproducible cache path and recovery behavior, but no source-specific manifest or download is authorized until license, size, checksum, and fields are verified. |
| 2026-07-16 | Registered and executed a bounded Schraivogel/Steinmetz chromosome 11 scPerturb smoke run. | Zenodo record 10044268 provides a small CC-BY-4.0 AnnData file with verified SHA-256 and size. The file is single-study K562 CRISPR data, so only leave-perturbation-out smoke claims are allowed. |
| 2026-07-16 | Preserved the first public-data negative result. | Across three smoke seeds, the context residual model did not beat no-change on RMSE and validation-selected abstention retained all test units. This is retained as exploratory evidence, not tuned away. |
| 2026-07-16 | Rejected `AdamsonWeissman2016_GSM2406675_10X001.h5ad` as the second smoke dataset. | The file downloaded and matched Zenodo MD5, but only 10 `nperts == 0` cells had missing perturbation labels and 6 cells had `*`; treating these as controls would make the benchmark semantics fragile. |
| 2026-07-16 | Registered and executed `DatlingerBock2017_TCR_CRISPR` as the second public-data smoke dataset. | The file is independent of Schraivogel, CC-BY-4.0 under the same Zenodo record, has explicit `control` cells, six replicates, and stimulated/unstimulated context labels. Claims remain limited to single-study leave-perturbation-out smoke. |
| 2026-07-16 | Fixed benchmark Markdown aggregation to preserve dataset-seed units. | The previous Markdown table grouped by seed and model only, which collapsed different datasets sharing seed IDs. The machine-readable table still had dataset IDs, but the report summary needed a dataset-aware macro unit. |
| 2026-07-16 | Container build remains unverified on this host. | `docker`, `apptainer`, and `singularity` commands are not available in PATH, so no container build is reported as passing. |
| 2026-07-16 | Added explicit ordered-gene AnnData loading and a bounded two-dataset leave-study-out smoke command. | The two registered AnnData files share only 78 `var_names`, so multi-study evaluation must select an audited common gene set rather than silently using each file's first 512 genes. |
| 2026-07-16 | Ran leave-study-out smoke with `SchraivogelSteinmetz2020` held out and Datlinger/Bock used for fitting/calibration. | This is the first true study-level holdout smoke in the repository, but it is narrow: two datasets, one held-out study, 78 shared genes, all from the same scPerturb Zenodo catalogue. It remains exploratory and not confirmatory external-generalization evidence. |
| 2026-07-16 | Preserved the leave-study-out negative result and abstention failure. | Across seeds 0, 1, and 2, context residual RMSE was worse than no-change and split-conformal 90% coverage was far below nominal; validation-selected abstention retained zero test units. No threshold was selected on the test set. |
| 2026-07-16 | Added and ran `context-unavailable` leave-study smoke. | Offline test delta construction still uses held-out controls as labels, but the model/context encoder receives only training-study controls. This explicit separation prevents silently treating evaluation labels as test-time cellular context. |
| 2026-07-16 | Added optional GRN soft-prior support behind explicit configuration. | GRN edge lists must declare source provenance, are aligned to the frozen model gene set, report mapped and unmapped edges, and are used only as optional output smoothing. A synthetic fixture smoke has run; no real GRN prior or biological GRN ablation has been evaluated. |
| 2026-07-16 | Registered a TRRUST v2 human edge-list mirror and ran a matched Papalexi real-data GRN smoke. | The official TRRUST host refused the connection during retrieval; the exact GitLab mirror URL, SHA-256, CC-BY-SA-4.0 attribution, DOI, filtering rule, and limitations are recorded in `configs/grn/trrust_v2_papalexi512.provenance.json`. Only two of 512 model genes formed mapped edges, so this is an engineering ablation, not a complete regulatory prior. |
| 2026-07-16 | Standardized synthetic smoke calibration output to 80%, 90%, and 95% intervals. | Real-data smoke commands already emitted all three nominal levels; synthetic smoke now follows the same machine-readable contract for M6/M9 reproducibility. |
| 2026-07-16 | Ran the reverse two-dataset leave-study smoke with `DatlingerBock2017` held out. | This closes the obvious single-direction loophole in the bounded two-study smoke. The result is still negative: no-change remains the strongest baseline, context residual is worse, and validation-selected abstention retains all test units. |
| 2026-07-16 | Made residual rank and ensemble size explicit configuration fields and included them in synthetic run IDs. | Capacity and epistemic-ensemble ablations must be independently identifiable in manifests and aggregate reports; defaults remain rank 2 and ensemble size 3. |
| 2026-07-16 | Added a validation-only null guard and explicit unit metadata in metric tables. | The guard falls back to no-change unless calibration shows residual improvement at a supported OOD score; study/context/perturbation/replicate fields make macro aggregation auditable. A revision-recorded two-study rerun found no mean-RMSE improvement over no-change. |
| 2026-07-16 | Re-ran the null-guard leave-study matrix after clean commit `d826d65`. | All four two-study summaries contain clean revision-recorded manifests and hierarchical macro/null-dominance tables. The guard exactly matched no-change and did not improve mean RMSE; results are retained as negative evidence. |
| 2026-07-16 | Required a minimum 5% relative calibration gain in at least 50% of calibration units before null-guard residual use. | This fixed, validation-only guard rule reduces sensitivity to one favorable calibration unit; values are recorded in every run manifest and are not selected on test data. |
| 2026-07-16 | Rechartered the method direction around null dominance and prediction headroom. | The current two-study matrix is largely no-change dominated and has no units meeting the fixed 5% response-headroom stratum, so the credible next contribution is headroom-aware selective prediction rather than claiming the residual model is already superior. |
| 2026-07-16 | Added an optional PyTorch context-residual backend with a heteroscedastic head and explicit `cpu`/`cuda`/`auto` device selection. | The default sklearn CPU path remains unchanged; the backend provides a bounded GPU-capable implementation without introducing a large foundation model. CUDA availability is environment-dependent and is not claimed as locally verified. |
| 2026-07-16 | Added headroom strata and headroom-aware decision scores to aggregate reports. | Null-dominated, near-null, and response-headroom units are now separated as an audit diagnostic; the decision score rewards prediction only in response-headroom regimes and penalizes overreach elsewhere. Oracle labels are never used for model or threshold selection. |
| 2026-07-16 | Connected backend selection to all smoke commands and executed `configs/synthetic_torch_cpu_smoke.json`. | The same configuration-driven pipeline now produces a Torch CPU manifest and uncertainty artifacts; the run is an engineering backend check, not a scientific comparison. |
| 2026-07-16 | Added a response-headroom discovery protocol. | The protocol defines the nontriviality gate needed to prevent the rechartered decision score from being trivially won by always returning no-change. |
| 2026-07-16 | Added the `split-audit` CLI and revision/seed manifest for the complete synthetic OOD/context matrix. | M2 leakage checks are now runnable as one auditable command covering all seven required protocols in both context modes; the command does not inspect held-out response values. |
| 2026-07-16 | Added a CPU-only synthetic ablation matrix for rank 1/2/4 capacity and the optional GRN prior. | The matrix uses the same smoke and report commands, records paired comparisons and calibration artifacts, and is explicitly engineering validation; it does not substitute for real-data GRN or capacity ablations. |
| 2026-07-16 | Corrected the Dockerfile to copy the model card from its actual `docs/` location and added a container-input regression test. | The previous Dockerfile referenced a nonexistent root `MODEL_CARD.md`, which would have caused a build-time failure; Docker execution remains unverified because no container engine is installed locally. |
| 2026-07-16 | Added `real-ood-audit` to enumerate protocol capability on registered AnnData before model fitting. | It records supported and unsupported held-out values under both context modes and propagates any real leakage-audit failure; this prevents missing donor metadata from being mistaken for a negative model result. |
| 2026-07-16 | Freeze the OOD capability audit revision before writing output files. | Provenance no longer depends on whether the chosen output directory is tracked, ignored, or new. |
| 2026-07-16 | Added `real-ood-smoke` for parameterized multi-AnnData predictive OOD runs. | It reuses the common-gene alignment, training-only controls, offline evaluation controls, shared baselines, UQ, null guard, and report artifacts; the first cell-type run is explicitly exploratory. |
| 2026-07-16 | Kept real combination OOD fail-closed when training delta labels require an evaluation-only context control. | The predeclared CTSD combination command stopped before metric generation with an explicit unsupported-capability error. Evaluation controls will not be reused for model fitting; a future combination adapter must provide independent training controls or remove the affected context from model partitions. |
| 2026-07-16 | Extended `real-ood-audit` with a separate `prediction_status` and control-support error. | A constructible split is not sufficient for a trainable pseudobulk prediction run; the audit now identifies candidates whose training/calibration delta labels would require evaluation-only controls. |
| 2026-07-16 | Added `scripts/run_real_celltype_ood_matrix.sh`. | The clean three-seed cell-type matrix is now reproducible from one bounded command for both context-access policies; it only uses already registered cached files and does not alter frozen splits or thresholds. |
| 2026-07-16 | Added a control-supported synthetic combination model contract test. | It removes non-held perturbations from the held context, preserves controls, and verifies the residual model can fit and predict a held combination without requiring evaluation controls for model fitting; the current real CTSD slice does not satisfy this support condition. |
| 2026-07-16 | Registered the independent Aissa/Benevolenskaya PC9 drug AnnData file after verifying Zenodo provenance, CC-BY-4.0 licensing, size, and SHA-256. | The 45.9 MB file contains explicit control, two single drugs, and one combination. Empty cell-type/replicate metadata and 14,580 non-positive library sizes are recorded limitations; the adapter applies a predeclared `min_library_size=1` QC filter and reports the exclusion. |
| 2026-07-16 | Preserved the Aissa combination smoke as a one-unit exploratory result and made single-row low-rank predictions obey the shared 2-D contract. | The held combination yields one GEO aggregate unit, so paired bootstrap CIs are not estimable and are recorded as missing (`n_units=1`). The three-seed result is not confirmatory and does not establish drug-combination generalization. |
| 2026-07-16 | Added a second independent study, Papalexi/Satija 2021 ECCITE arrayed RNA, and ran a three-seed three-dataset leave-study-out matrix in both context modes. | The 52.3 MB CC-BY-4.0 file has explicit controls and `hto` sample labels, but no donor/time/dose/laboratory fields. The matrix uses 64 audited common genes and is exploratory external validation only. |
| 2026-07-16 | Re-ran the real OOD capability audit on all three registered smoke datasets using 64 common genes. | The expanded audit has 186 protocol/access rows: 94 constructible and trainable, 90 constructible but prediction-unsupported under the control-access contract, and 2 donor rows split-unsupported. Capability remains distinct from predictive evidence. |
| 2026-07-16 | Re-ran the capability audit across the four earlier registered datasets after adding laboratory-held-out. | `reports/real_ood_audit_four/` contains 208 rows across all eight protocols: 106 split/prediction-supported, 98 prediction-unsupported under the training-control contract, and 4 split-pending rows for constant/unreported donor or laboratory metadata. This is capability/leakage evidence only. |
| 2026-07-16 | Ran the complete five-dataset capability audit after adding laboratory-held-out. | `reports/real_ood_audit_five/` contains 230 rows across all eight protocols: 122 split/prediction-supported, 106 prediction-unsupported under the training-control contract, and 2 split-pending rows. This remains a capability audit, not predictive evidence. |
| 2026-07-16 | Screened the Zenodo `DatlingerBock2021.h5ad` candidate for donor/platform expansion but did not register it. | The catalogue metadata list a 33,600,780-byte file, but a valid checksum-verified payload and observation-field audit were not completed. No candidate data or metrics were retained; the four-dataset scope was unchanged at the time of this screening. |
| 2026-07-16 | Registered and executed the independent SciPlex3 A549 drug screen from Zenodo record 14638780. | The gzip source and decompressed AnnData payload were independently checksum/size verified, licensed CC-BY-4.0, and exercised through a resumable compressed-source cache path. The file has replicate, plate, dose, and time fields but no donor field; results are bounded exploratory drug/leave-study evidence only. |
| 2026-07-16 | Ran the SciPlex3-only real OOD capability audit across all eight protocols and both context policies. | `reports/real_ood_audit_sciplex3/` contains 28 rows. Leave-study, laboratory, donor, cell-type, family, and joint protocols are unsupported with one study; leave-combination is unsupported due to no held combination candidate; leave-perturbation splits are constructible but prediction-unsupported because training/calibration controls are unavailable under the frozen contract. This is a capability audit, not a predictive result. |
| 2026-07-16 | Added `leave-laboratory-out` as an eighth frozen OOD protocol. | Laboratory-held-out splits now share the donor/study control-access and leakage-audit contract, while constant or unreported laboratory metadata remain unsupported in real-data audits. The synthetic fixture supplies two laboratories for a positive protocol test. |
| 2026-07-16 | Added fixed dataset-selection sensitivity analysis for the frozen four-dataset single-study aggregate. | The analysis reports the full registered set and every leave-one-dataset-out subset without performance-based selection. Context residual is worse than no-change in the full set and three leave-one-out subsets, but the direction reverses when Schraivogel is excluded, demonstrating heterogeneity rather than a stable improvement. Sparse two-dataset null-guard rows are not treated as four-dataset evidence. |
| 2026-07-16 | Extended the release audit with wheel installation and CLI verification. | The audit now builds with `pip wheel . --no-deps`, installs the produced wheel into a temporary target, and runs `python -m perturbshift_uq.cli --help`; this verifies package assembly and entry-point import without claiming dependency, container, or GPU validation. |
| 2026-07-16 | Re-ran the configuration-driven synthetic end-to-end chain on the latest commit. | Three synthetic seed smoke runs, report aggregation, and the 16-row split-audit matrix completed in a temporary output directory. The generated metrics are engineering validation only and are not substituted for real-data evidence. |
| 2026-07-16 | Added an unexecuted GitHub Actions CPU quality/smoke workflow. | `.github/workflows/ci.yml` codifies installation, pytest, Ruff, mypy, three-seed smoke/report aggregation, split-audit, and artifact upload. Remote CI status is intentionally not claimed until a provider runs it. |
| 2026-07-16 | Added a rerunnable machine-readable environment audit. | `scripts/environment_audit.py` records current Python/CPU/memory/disk, package versions, Git state, and optional Torch CUDA/MPS availability in `reports/environment_audit.json`; it does not infer benchmark or biological results. |
| 2026-07-16 | Added explicit Apple MPS support to the optional Torch backend. | `device=mps` is now validated in both config classes and the model; the MPS contract test and `configs/synthetic_torch_mps_smoke.json` completed locally. This is bounded engineering validation, not CUDA or scientific evidence. |
| 2026-07-16 | Refreshed the environment and release audit reports after the MPS commit. | The latest local audit records revision `ac2782a292b131dee835d061555f0e0c5ba78f62`; the release quality gates passed, while container-engine detection remains false. |
| 2026-07-16 | Made the Dockerfile consume the committed lock file and match the audited Python 3.9 contract. | The image now installs `requirements.lock` before the package with `--no-deps`; this improves deterministic inputs without claiming an image build on a host with no container engine. |
| 2026-07-16 | Extended `scripts/release_audit.py` to execute a real Docker/Podman build and synthetic container smoke when a compatible engine is available. | On the current host no Docker-compatible engine is present, so `container_checks` is empty and `container_build_verified=false`; this is an explicit pending state, not a pass. |
| 2026-07-16 | Added unit coverage for both conditional container-audit branches. | Tests simulate command construction only; they do not replace an actual image build. |
| 2026-07-16 | Registered `DatlingerBock2021_TCR_CRISPR` after a bounded checksum/license/field audit. | Zenodo record 10044268 lists CC-BY-4.0 and an MD5 matching the downloaded 33,600,780-byte file; the independently computed SHA-256 and AnnData observation-field audit are recorded in the manifest. Donor/laboratory remain unreported. |
| 2026-07-16 | Ran three-seed Datlinger/Bock 2021 perturbation smoke and a five-file leave-study-out direction. | The single-study summary and leave-study summary are committed under `reports/datlinger_bock_2021_smoke_summary/` and `reports/leave_study_datlinger2021_summary/`; both are exploratory negative evidence and use the registered checksum. |
| 2026-07-16 | Re-ran the five-file Datlinger/Bock 2021 leave-study direction in `context-unavailable` mode from clean commit `653ca74`. | Three seeds evaluated 96 held-out perturbation-context units each using 64 aligned genes. Context residual RMSE was `0.094193` versus no-change `0.058897`; the validation-only null guard exactly matched no-change. This is negative exploratory evidence, not a generalization claim. |
| 2026-07-16 | Re-ran the four-configuration synthetic capacity/GRN matrix from clean commit `f204fd4`. | Rank 1, rank 2, rank 4, and synthetic-GRN runs completed on CPU with clean manifests; outputs remain ignored generated artifacts under `reports/synthetic_ablation_summary/`. This is engineering validation only. |
| 2026-07-19 | Hardened the optional PGAA headroom bridge for reproducibility. | `PGAAInputs` now preserves the perturbation label, `PGAAResult` no longer reports the generic group label, and headroom summaries retain the textual target gene instead of Python's process-randomized `hash()`. Control-labelled rows cannot be treated as perturbed cells. Added tests that run without the optional PGAA dependency. |
| 2026-07-19 | Aligned release-audit lint scope with the declared CI scope. | `scripts/release_audit.py` now runs Ruff over `src`, `tests`, and `scripts`, matching `.github/workflows/ci.yml`; a regression test guards the command scope. |

## Milestones and Progress

| Milestone | Status | Acceptance boundary |
|---|---|---|
| M0 Repository and environment audit | Complete | `pyproject.toml`, lock file, README, rerunnable `scripts/environment_audit.py`, `reports/environment_audit.json`, and quality configuration exist. The current snapshot records Python 3.9.6, 8 logical CPUs, 8 GiB RAM, MPS available, and CUDA unavailable. |
| M1 Data contract, fixture, registry | Complete | Synthetic fixture, canonical contract, directory registry validation, local and resumable HTTPS cache/checksum verification, and unmapped-gene reporting implemented. Latest validation on 2026-07-16: 32 total pytest tests passed; no network or real data used. |
| M2 OOD splits and leakage audit | Complete | Eight OOD protocols (including laboratory-held-out), both context modes, frozen partitions, hard-fail leakage audits, and a matrix CLI are implemented. Validation on 2026-07-16: 67 pytest tests, ruff, and mypy passed; `split-audit` emitted 16 rows with non-empty audit checks and a revision/seed manifest. |
| M3 Strong baselines | Complete | Eight mandated baselines share a pseudobulk delta contract and passed unit tests. Validation on 2026-07-16: 21 pytest tests passed; ruff passed. |
| M4 Evaluation and reporting | Complete | Unit-level delta metrics with explicit study/context/perturbation/replicate fields, macro summaries, hierarchical benchmark aggregation, null-dominance headroom tables, and manifest-backed CSV/JSON artifacts are implemented. Latest validation on 2026-07-16: 51 pytest tests passed; ruff and mypy passed. |
| M5 Context-conditioned residual model | Complete | Control-only context encoder, low-rank interaction residual ensemble, mean output, two uncertainty sources, optional audited GRN soft-prior smoothing, and optional PyTorch heteroscedastic backend pass CPU/MPS contract tests. Latest validation on 2026-07-16: 68 pytest tests passed; ruff and mypy passed. |
| M6 Calibration and abstention | Complete | Split conformal intervals at 80%, 90%, and 95%, coverage/width metrics, OOD scores, validation-only abstention threshold, and an optional validation-only null guard are implemented. Latest validation on 2026-07-16: 51 pytest tests passed; ruff and mypy passed. |
| M7 Registered real-data external evaluation | Partial | Six licensed, checksum-verified public smoke datasets are registered and fetched. Leave-perturbation-out and bounded leave-study-out now include Datlinger/Bock 2021; bounded leave-cell-type-out and one-unit PC9 drug-combination smokes also run under the documented access contract. The expanded capability audit covers all eight protocol families; donor/laboratory-held-out prediction is unsupported because metadata are unreported or constant, and broad platform/combination evidence remains pending. |
| M8 Statistics, ablations, failures | Partial | Paired unit-level bootstrap, risk-coverage, failure-case tables, three synthetic seed runs, registered public-data smoke runs, leave-study matrices, fixed full/leave-one-dataset-out sensitivity, null-guard diagnostics, synthetic rank/GRN ablations, and matched three-seed real TRRUST and capacity matrices are complete. Broader hierarchical summaries, donor/laboratory strata, and combination evidence remain pending. |
| M9 Reproducibility release | In progress | Documentation, dataset notes, model card, benchmark protocol, configuration-driven sklearn/Torch smoke CLI, type check, machine-readable public smoke reports, extended OOD reproduction script, optional GPU backend, and Dockerfile exist; Docker/Apptainer/Singularity builds cannot be validated locally because those executables are unavailable. Broad external benchmark execution remains pending. |

## Non-negotiable Protocol

- A split is by perturbation-context or higher-level group, never random cells alone.
- Every fit operation is trained only on training rows and frozen before validation/test application.
- The test context may expose only control cells in `context-available` protocols; perturbed test cells are never used before frozen evaluation.
- Calibration, abstention thresholds, feature selection, and hyperparameter selection use training/validation only.
- Dataset exclusions and negative results remain in the technical report.
- GRN inputs are optional, versioned external priors; they cannot be built from held-out perturbation labels.

## Milestone Records

### M0

- Completed: independent Git repository; Python package metadata; ignore policy for data and checkpoints; README; environment audit; reproducible dependency record.
- Actual verification: `python3 -m pytest -q` returned `4 passed`; `python3 -m ruff check src tests` returned `All checks passed`.
- Finding: a project-local virtual-environment dependency install did not complete; system Python has the required runtime/test/lint packages, while `mypy` is absent. This is recorded rather than treated as a passing type check.
- Next: M2 OOD split and leakage audit.
- Blocker: none for M2.

### M1

- Completed: `PerturbationDataset` canonical matrix contract; deterministic synthetic fixture; registry manifest and checksum validation; atomic local cache helper; unmapped gene report.
- Actual verification: covered by the four executed tests noted above.
- Negative/result boundary: no real data were downloaded, adapted, or benchmarked at this milestone.
- Next: M2 OOD split and leakage audit.
- Blocker: none.

### M2

- Completed: leave-study, leave-donor, leave-cell-type, leave-perturbation, leave-perturbation-family, leave-combination, and joint new-context/new-perturbation split builders; `context-available` and `context-unavailable` access modes; hard-fail partition, control-access, replicate, group, and combination audits.
- Actual verification: `python3 -m pytest -q` returned `13 passed`; `python3 -m ruff check src tests` returned `All checks passed`.
- Finding: the joint OOD protocol conservatively removes both the held context and held perturbation from fitting, while the test target remains their intersection.
- Next: M3 strong baselines.
- Blocker: none.

### M3

- Completed: matched control-subtracted pseudobulk delta table; no-change, global mean, context mean, perturbation mean, additive, ridge, PCA low-rank, and pathway-family nearest-neighbor baselines.
- Actual verification: `python3 -m pytest -q` returned `21 passed`; `python3 -m ruff check src tests` returned `All checks passed`.
- Finding: unknown contexts and perturbations explicitly fall back to the training global mean; no test labels are consulted.
- Next: M4 evaluation and reporting.
- Blocker: none.

### M4

- Completed: unit-level RMSE, Pearson, Spearman, R2, direction accuracy, and top-k DEG overlap metrics; explicit study/context/perturbation/replicate fields; hierarchical macro summaries; CSV plus JSON run-manifest writer.
- Actual verification: `python3 -m pytest -q` returned `49 passed`; `python3 -m ruff check src tests` and `python3 -m mypy src` passed.
- Finding: constant-prediction baselines have undefined correlations, which are represented as missing rather than coerced to a favorable value.
- Next: M5 context-conditioned residual model.
- Blocker: none.

### M5

- Completed: control-only context encoder, perturbation one-hot encoder, low-rank context-perturbation interaction residual, baseline residual connection, bootstrap ensemble epistemic standard deviation, residual standard deviation, and optional GRN soft-prior output smoothing from an audited edge list.
- Actual verification: `python3 -m pytest -q` returned `51 passed`; `python3 -m ruff check src tests` returned `All checks passed`; `python3 -m mypy src` reported no issues in 17 source files.
- Limitation: the default sklearn path remains CPU. The optional PyTorch backend has verified CPU and Apple MPS contract/smoke runs; CUDA execution is unavailable on this host and remains unverified.
- Next: M6 calibration and abstention.
- Blocker: none.

### M6

- Completed: split-conformal calibration, 80%/90%/95% interval outputs for synthetic and real smoke commands, coverage error, width, OOD score, validation-only abstention threshold utilities, and a no-change null guard whose threshold is derived only from calibration units.
- Actual verification: `python3 -m pytest -q` returned `51 passed`; `python3 -m ruff check src tests` returned `All checks passed`; `python3 -m mypy src` reported no issues in 17 source files. A fresh CPU synthetic and one real-data smoke both completed, and aggregate report generation wrote benchmark, calibration, and null-dominance artifacts.
- Next: connect the frozen pipeline to the CLI and CPU smoke benchmark.
- Blocker: none.

### M9 (partial)

- Completed: README development commands, benchmark protocol, dataset registry notes, limitations, reproducibility checklist, model card, technical report, and synthetic CPU smoke CLI.
- Actual verification: `python3 -m perturbshift_uq.cli smoke --output-dir reports/smoke` completed and wrote benchmark CSV and manifest. `configs/synthetic_torch_cpu_smoke.json` also completed with `backend=torch`, `device=cpu`, and two training epochs; the output is explicitly classified as synthetic engineering validation.
- Remaining: Docker/Apptainer build validation, remote CI execution, CUDA execution, and broader registered public-data external validation. The optional PyTorch backend is not a substitute for a CUDA run.
- Next: obtain an approved container/GPU environment or a donor/platform-resolved licensed dataset; no unsupported scientific claim is inferred from the current smoke evidence.
- Blocker: Docker/Apptainer/Singularity are unavailable locally; no true leave-study or leave-donor external benchmark matrix has been registered yet.

### M8 (partial)

- Completed: paired perturbation-context bootstrap, risk-coverage curve, failure-case table, and three actual synthetic seed runs.
- Actual verification: `./scripts/run_synthetic_seeds.sh` completed. Macro RMSE was 0.169915, 0.143948, and 0.146497 for seeds 0, 1, and 2. Per-run CSV/JSON artifacts were written to ignored `reports/synthetic_seed_*` directories.
- Boundary: these are synthetic-fixture results, not real-data statistics or a scientific conclusion.
- Remaining: broader external-generalization strata, donor/laboratory/platform evidence, and sufficiently powered combination evidence.
- Blocker: true external-generalization statistics require comparable multi-study, multi-donor, or multi-cell-type registered data.

### M8 (capacity configuration smoke)

- Completed: exposed `model_rank` and `ensemble_size` in synthetic and AnnData smoke configurations, validated positive values, required consistent values across multi-study configs, and included them in synthetic run IDs. Synthetic runs now emit the standard `selective_risk.csv` artifact required by report aggregation. The report also preserves a `null_guarded_residual` model row.
- Actual verification: `python3 -m perturbshift_uq.cli smoke --config configs/synthetic_capacity_rank1.json --output-dir reports/synthetic_capacity_rank1` completed with context-residual RMSE 0.138178; `python3 -m perturbshift_uq.cli smoke --config configs/synthetic_capacity_rank4.json --output-dir reports/synthetic_capacity_rank4` completed with RMSE 0.198905; `python3 -m perturbshift_uq.cli report reports/synthetic_capacity_rank1 reports/synthetic_capacity_rank4 --output-dir reports/synthetic_capacity_summary` completed. Both runs retained all test units under the validation-selected threshold.
- Boundary: these are synthetic engineering capacity checks, not real-data ablations or evidence that either capacity is scientifically preferable. No GPU implementation is implied.

### M8 (real Papalexi capacity matrix)
- Input: the registered Papalexi/Satija 2021 file, identical ETV7 leave-perturbation-out split, 512 genes, CPU sklearn backend, and three seeds for each capacity configuration.
- Output: `configs/papalexi_satija_2021_capacity_rank1.json`, `configs/papalexi_satija_2021_capacity_rank4.json`, `scripts/run_real_papalexi_capacity_matrix.sh`, and the aggregate report under `reports/real_papalexi_capacity_summary/`.
- Actual verification: nine runs completed on clean commit `b63ae6a`. Context-residual RMSE was `0.053938 +/- 0.002481` for rank 1/ensemble 1, `0.052794 +/- 0.002793` for rank 2/ensemble 3, and `0.051942 +/- 0.001574` for rank 4/ensemble 5 (unit-level standard deviations across six held-out units per capacity). No-change remained `0.049936 +/- 0.003092` across the matrix.
- Boundary: all configurations are the same one-cell-line smoke slice and use a held-out perturbation rather than an external context. These results are exploratory capacity diagnostics, not evidence of a generally preferred rank or improved biology; the rank-4 mean is still worse than no-change.

### M8 (synthetic ablation matrix)

- Completed: added `scripts/run_synthetic_ablation_matrix.sh`, which runs the common CPU smoke pipeline for rank 1/ensemble 1, rank 2/ensemble 3, rank 4/ensemble 5, and rank 2 with the optional synthetic GRN prior, then aggregates all four runs with the standard report command.
- Actual verification: the matrix completed on 2026-07-16. Macro RMSE values were 0.138178 (rank 1), 0.164900 (rank 2, no GRN), 0.198905 (rank 4), and 0.1735 (rank 2, GRN; values are from the generated benchmark artifacts). Each run emitted benchmark, calibration, selective-risk, failure-case, and paired-bootstrap artifacts.
- Negative/result boundary: this is a deterministic synthetic engineering matrix. The runs are not biological evidence, do not establish a preferred capacity, and do not satisfy the pending real-data GRN/no-GRN ablation requirement. The clean rerun records commit `f204fd4` in all four manifests.
- Next: retain the matched real-data GRN and capacity artifacts as the relevant ablations; no biological GRN effect or preferred capacity is claimed.
- Blocker: real-data GRN source/license and broader external OOD strata remain unavailable.

### M8 (null-guard leave-study matrix)

- Completed: re-ran both held-out study directions in `context-available` and `context-unavailable` modes for seeds 0, 1, and 2 after clean commit `d826d65`. Each run includes the validation-only `null_guarded_residual` row and explicit unit metadata; four aggregate directories include `benchmark_macro_summary.csv`, `null_dominance_results.csv`, `headroom_strata_summary.csv`, and `headroom_decision_summary.csv`.
- Actual verification: all 12 seed manifests under `reports/null_guard_leave_study_*_seed*/benchmark_manifest.json` record clean revision `d826d65`.
- Negative finding: with `SchraivogelSteinmetz2020` held out, null-guarded RMSE was 0.620360 in both context modes, exactly matching no-change at 0.620360. With `DatlingerBock2017` held out, null-guarded RMSE was 0.215933 in both modes, exactly matching no-change. The guard therefore avoided the failed residual but did not establish improvement or reliable risk reduction beyond a no-change fallback.
- Null-dominance finding: no-change was oracle-best for 71.6049% of Schraivogel context-available units, 66.6667% of Schraivogel context-unavailable units, and 99.2908% of Datlinger units in both access modes. Mean oracle-best RMSE was only 0.000472 to 0.000650 below no-change for Schraivogel and 0.000018 below no-change for Datlinger. This indicates a null-dominated benchmark slice with very little prediction headroom.
- Headroom-strata finding: using a fixed 5% relative oracle-headroom threshold, no evaluated unit reaches `response_headroom`. Schraivogel has 23/81 `near_null` units in context-available mode and 27/81 in context-unavailable mode; Datlinger has 2/282 `near_null` units in each access mode. All remaining units are `null_dominated`.
- Headroom-decision finding: because response-headroom units are absent, no model receives response-gain credit. No-change and null-guarded residual score 0.000000 utility in all four summaries, while fitted predictive models have negative utility from overreach. The generated `headroom_decision_results.csv` and `headroom_decision_summary.csv` files are retained as diagnostics and are not used for fitting or selection.
- Boundary: these are still two small same-catalog smoke files over 78 common genes, not confirmatory external generalization or a proof of calibrated rejection.
- Recharter: see `docs/METHOD_RECHARTER.md`. The next credible methods claim is headroom-aware selective prediction under registered OOD splits, not a superior residual predictor on the current evidence.

- Guard rule: residual use requires at least `0.05` relative RMSE gain over no-change and at least `0.50` of calibration units meeting that criterion. Otherwise the prediction is no-change. The increase from the earlier lower support fraction to the current majority-support rule is a conservative, pre-test revision recorded here; it is not tuned on held-out test units.

### M9 (additional progress)

- Completed: strict JSON smoke configuration, AnnData local-file adapter, Dockerfile, and an executed `python3 -m mypy src` type check.
- Actual verification: `python3 -m pytest -q` returned `29 passed`; ruff passed; mypy reported `Success: no issues found in 16 source files`.
- Finding: Docker, Apptainer, and Singularity are not installed on this host, so the container definition has not been built and this is not reported as verified.

### M9 (container input audit)

- Completed: corrected the Dockerfile model-card source path, aligned the base image with the Python 3.9 contract, installed the committed lock file, and added a regression test for all documented container inputs.
- Actual verification: `python3 -m pytest -q` returned `58 passed`; the Dockerfile input audit and `git diff --check` passed. The Dockerfile now references the existing `docs/MODEL_CARD.md` source.
- Boundary: no container image was built. `docker`, `podman`, `apptainer`, and `singularity` are unavailable on the current host, so build/runtime reproducibility remains unverified.
- Next: perform a real container build and CPU smoke inside the image when an approved container engine becomes available.
- Blocker: local container-engine availability.

### M9 (release audit)

- Completed: added `scripts/release_audit.py`, which emits a machine-readable JSON audit for required release files, tracked files over 50 MB, pytest/ruff/mypy, dataset registry validation, and container-engine availability.
- Actual verification: `python3 scripts/release_audit.py --output reports/release_audit.json` returned quality pass; pytest (69 tests), Ruff, mypy, dataset validation, wheel build, temporary target installation, and CLI help all passed. The audit found no missing required files, no tracked file over 50 MB, and all local container engines unavailable. `container_build_verified` therefore remains false.
- End-to-end verification: `scripts/run_synthetic_seeds.sh` semantics were rerun in a temporary directory with `configs/synthetic_seed_0.json`, `configs/synthetic_seed_1.json`, and `configs/synthetic_seed_2.json`; `report` aggregated 54 benchmark rows and `split-audit` emitted 16 protocol/context rows. No generated temporary outputs were added to Git.
- Boundary: the script intentionally does not claim a container build or GPU run without executing those operations.
- Packaging verification: `python3 -m pip wheel --no-deps . -w /tmp/perturbshift_wheel` built `perturbshift_uq-0.1.0-py3-none-any.whl`; installing that wheel into a clean target directory and running `python3 -m perturbshift_uq.cli --help` passed. This validates package assembly only, not dependency installation or container reproducibility.

### M9 (release-audit scope refresh, 2026-07-19)

- Completed: extended the release audit's Ruff check to `src`, `tests`, and `scripts`, matching the declared CI scope; added a regression test for that command contract and refreshed `reports/release_audit.json`.
- Actual verification: `python3 -m pytest -q` returned `77 passed, 3 skipped`; `python3 -m ruff check src tests scripts` returned `All checks passed`; `python3 -m mypy src` returned success for 20 source files; `python3 scripts/release_audit.py` returned `quality=pass`.
- Skip/boundary: three PGAA-dependent runtime tests remain skipped because the optional PGAA package is not installed. Container build verification remains false because no compatible engine is available. No biological result or external generalization claim is added by this maintenance change.
- Next: run the same release audit in an approved container/GPU environment and complete donor/laboratory/platform and broad combination evaluations when licensed data and resources are available.

### M1/M7 data-ingress hardening

- Completed: version-keyed registry loading, duplicate detection, expanded experimental provenance fields, HTTPS-only source enforcement, safe cache filenames, resumable `.partial` downloads, exact expected-size checks, SHA-256 promotion, and `dataset validate` / `dataset fetch` CLI commands.
- Actual verification: `python3 -m pytest -q` returned `32 passed`; `python3 -m ruff check src tests` returned `All checks passed`; `python3 -m mypy src` reported no issues in 16 source files. Resume behavior was tested with a local in-memory HTTP response; no network request or real dataset download occurred.
- Negative/result boundary: this infrastructure did not satisfy M7 by itself at the time it was completed. Later M7 records below supersede the then-missing dataset manifest, adapter configuration, split, and real-data result.
- Next: see the current M7 and M8 records below.
- Blocker: none for the already implemented data-ingress infrastructure.

## Current External-Data Gate

M7 has six bounded smoke datasets. The Schraivogel/Steinmetz, Datlinger/Bock 2017, Datlinger/Bock 2021, Papalexi/Satija, Aissa/Benevolenskaya, and SciPlex3 A549 files are registered with source URL, accession, CC-BY-4.0 license, expected size, SHA-256 checksum, provenance, and intended split fields. They support bounded leave-perturbation-out, leave-study, leave-cell-type, and one-unit drug-combination runs under the documented access contract. The Datlinger/Bock 2021 leave-study matrix has now run in both context modes with three seeds. They still do not satisfy donor, laboratory, platform, or confirmatory broad external-generalization claims. Any additional public dataset must pass the same license, size, checksum, and field audit before download or evaluation.

### M7 (partial)

- Completed: registered `SchraivogelSteinmetz2020_TAP_SCREEN_chr11` and `DatlingerBock2017_TCR_CRISPR`; fetched both Zenodo files through checksum-verified cache promotion; adapted both through AnnData smoke configurations; ran seeds 0, 1, and 2 under frozen leave-perturbation-out splits for `CTSD_+_1784725.23-P1P2` and `Tcrlibrary_REL_2`.
- Actual verification: `python3 -m perturbshift_uq.cli dataset validate --registry-dir configs/datasets` validated two manifests; six `real-smoke` commands completed and wrote manifests; `python3 -m perturbshift_uq.cli report reports/real_schraivogel_chr11_seed0 reports/real_schraivogel_chr11_seed1 reports/real_schraivogel_chr11_seed2 reports/real_datlinger_bock_2017_seed0 reports/real_datlinger_bock_2017_seed1 reports/real_datlinger_bock_2017_seed2 --output-dir reports` generated aggregate CSV/JSON/Markdown reports.
- Negative finding: context residual RMSE across the six dataset-seed smoke units was 0.191470 +/- 0.148582, while no-change RMSE was 0.184308 +/- 0.141919. The residual model did not beat no-change in either registered public-data smoke dataset.
- Boundary: these are single-study leave-perturbation-out smoke results only. They cannot be used for leave-study-out, leave-donor-out, leave-cell-type-out, laboratory, platform, drug, or combination claims.
- Next: retain this historical negative result and use the later leave-study, capability-audit, and sensitivity records as the current evidence.
- Blocker: this historical two-dataset slice was narrow; no donor-resolved matrix is available in the registered data.

### M8 (additional public-data progress)

- Completed: three-seed aggregation, paired bootstrap comparisons, calibration summary, selective-risk summary, and failure-case table for the Schraivogel chromosome 11 and Datlinger/Bock smoke configurations.
- Actual verification: aggregate files exist at `reports/benchmark_results.csv`, `reports/calibration_results.csv`, `reports/ablation_results.csv`, `reports/selective_risk_results.csv`, `reports/failure_cases.csv`, `reports/run_manifests.json`, and `reports/benchmark_report.md`.
- Negative finding: validation-selected abstention retained all test units in every public-data seed, so selective RMSE equaled unselective residual RMSE and did not reduce risk.
- Remaining: the later hierarchical and dataset-selection summaries are complete for the frozen four-dataset aggregate; broader study/context heterogeneity remains limited by available metadata and sample size.

### M8 (real TRRUST GRN smoke)
- Input: frozen Papalexi/Satija ETV7 leave-perturbation-out CPU smoke, identical to the no-GRN three-seed runs, with 512 deposited genes and TRRUST v2 human soft prior (`grn_strength=0.2`).
- Output: `configs/papalexi_satija_2021_trrust_grn_smoke.json`, provenance-tracked edge lists under `configs/grn/`, and clean three-seed artifacts under `reports/real_papalexi_trrust_clean_summary/`.
- Actual verification: seeds 0, 1, and 2 completed on commit `f9c6ce7`; each run mapped 2 edges and 0 edges were unmapped. Mean context-residual RMSE was `0.052825` with GRN versus `0.052794` without GRN; no-change remained `0.049936`. This is a small exploratory engineering result and does not support a biological improvement claim.
- Failure/boundary: the first attempted prior was filtered to a different 64-gene set and correctly failed the strict no-mapped-edge check; it produced no metrics and was replaced by the gene-aligned 512-gene configuration. The external mirror is not treated as proof that the official host was reachable.
- Next: retain this completed negative GRN comparison and its later capacity/statistical synthesis; no biological GRN improvement is claimed.

### M5/M8 (synthetic GRN-prior engineering smoke)

- Completed: optional GRN prior loader, mapped/unmapped edge accounting, model gene-order alignment checks, explicit GRN source provenance, configuration validation, and synthetic fixture edge list.
- Actual verification: `python3 -m perturbshift_uq.cli smoke --config configs/synthetic_grn_smoke.json --output-dir reports/smoke_grn` completed with macro RMSE 0.1735. The manifest recorded `grn_mapped_edges = 3`, `grn_unmapped_edges = 1`, `grn_strength = 0.2`, and source `synthetic fixture GRN for unit and smoke testing only`.
- Boundary: this is a synthetic engineering smoke only. It is not a real GRN prior, not a GRN/no-GRN biological ablation, and not evidence of improved generalization.
- Remaining: no additional bounded GRN engineering task; broader GRN claims require denser, independently validated regulatory priors and remain out of scope for the current smoke data.

### M7 (bounded leave-study-out smoke)

- Completed: implemented explicit ordered common-gene AnnData loading, multi-dataset concatenation with `source_dataset`, namespaced `cell_id`, and namespaced `replicate`; added `real-study-smoke` CLI; ran seeds 0, 1, and 2 with `SchraivogelSteinmetz2020` held out and `DatlingerBock2017_TCR_CRISPR` used for training/calibration.
- Actual verification: `python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_schraivogel_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020` completed with 78 selected shared genes and 27 test units; the same command completed for seeds 1 and 2; `python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_seed0 reports/real_leave_study_schraivogel_seed1 reports/real_leave_study_schraivogel_seed2 --output-dir reports/leave_study_smoke_summary` generated aggregate machine-readable and Markdown outputs.
- Negative finding: context residual mean RMSE across the three leave-study smoke seeds was 1.051514 +/- 0.015467, while no-change mean RMSE was 0.620360 +/- 0.002413. The residual model was worse than every simple baseline in this bounded run.
- Calibration finding: mean 90% coverage error was 0.419785; mean 90% coverage was 0.480215, so the interval procedure was badly under-covering in this severe cross-study setting.
- Abstention finding: the validation-selected threshold retained zero test units in all three seeds, so selective RMSE is undefined rather than improved. This is recorded as an abstention failure, not a success.
- Boundary: this run is useful for leakage and reporting infrastructure, but it is not a confirmatory leave-study benchmark because it uses only two small registered smoke files with a 78-gene intersection and one held-out study direction.
- Next: add at least one additional compatible study or a more principled public benchmark matrix before making any broad external-generalization claim.

### M7 (bounded context-unavailable leave-study smoke)

- Completed: added `--context-mode context-unavailable` to `real-study-smoke`; ran seeds 0, 1, and 2 with `SchraivogelSteinmetz2020` held out. Held-out controls were used only as offline labels for test delta construction; model fitting, context encoding, calibration, and abstention thresholds used training-study controls only.
- Actual verification: `python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020` completed; the same command completed for seeds 1 and 2; `python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_unavailable_seed0 reports/real_leave_study_schraivogel_unavailable_seed1 reports/real_leave_study_schraivogel_unavailable_seed2 --output-dir reports/leave_study_unavailable_smoke_summary` generated aggregate outputs.
- Negative finding: context residual mean RMSE was 0.622086 +/- 0.002293, essentially tied with global/context mean and worse than no-change at 0.620360 +/- 0.002413.
- Calibration and abstention finding: mean 90% coverage error was 0.353783. Validation-selected abstention retained all test units, so selective RMSE equaled unselective context residual RMSE and did not reduce risk.
- Boundary: this is a protocol-access smoke, not evidence that context-unavailable extrapolation works.

### M7 (reverse bounded leave-study-out smoke)

- Completed: ran the reverse two-dataset leave-study smoke with `DatlingerBock2017` held out and `SchraivogelSteinmetz2020` used for training/calibration. Both `context-available` and `context-unavailable` modes were executed for seeds 0, 1, and 2 over the same 78 shared genes.
- Actual verification: `python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_datlinger_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json DatlingerBock2017` completed with 94 test units; the same command completed for seeds 1 and 2. The context-unavailable counterpart completed for seeds 0, 1, and 2. Aggregates were generated at `reports/leave_study_datlinger_smoke_summary/` and `reports/leave_study_datlinger_unavailable_smoke_summary/`.

### M7 (real OOD capability audit)

- Completed: added `src/perturbshift_uq/ood_audit.py` and the `real-ood-audit` CLI. It enumerates every observed held-out study, donor, cell type, perturbation, perturbation family, combination, and context/perturbation pair, then evaluates both context policies with the existing hard leakage audit.
- Actual verification: the cached two-dataset run used 78 common genes and produced 144 rows. The split audit reports 142 constructible rows and 2 donor-out rows unsupported because no training candidates remain when the only donor value is `not-reported-in-h5ad`; the prediction audit marks 70 rows trainable and 72 rows unsupported because training/calibration delta construction would require evaluation-only controls. Clean manifest revision `4d546e0` and machine-readable outputs are stored under ignored `reports/real_ood_audit/`.
- Boundary: capability is not predictive performance. Supported rows only prove that a frozen split can be constructed; they do not claim the residual model succeeds on those protocols.
- Next: rerun the audit from a clean commit and select a bounded, predeclared cell-type/combination predictive smoke only after inspecting unit counts and control support.
- Blocker: no donor-resolved public data are currently registered.

### M7 (first real cell-type OOD prediction smoke)

- Completed: parameterized `real-ood-smoke` and ran a predeclared `leave-cell-type-out` split with `T cells` held out from the two-dataset, 78-common-gene concatenation. Held-out controls were used for offline test delta labels and, only in `context-available`, context representation; training/calibration controls excluded them.
- Actual verification: the initial run produced 94 perturbation-context units and all standard benchmark, calibration, selective-risk, failure-case, and paired-bootstrap artifacts. No-change RMSE was `0.215933`; context residual RMSE was `0.268656`; null-guarded residual exactly matched no-change. 90% interval coverage was `0.940125` with coverage error `0.040125`; validation-only abstention retained all units (selective risk `0.268656`).
- Actual verification: a clean `context-unavailable` rerun at commit `c909abb` produced the same 94 units and the same RMSE/calibration values; its manifest records that only training-study controls entered model fitting and context encoding. This confirms the access-policy path, not an independent biological result.
- Statistics extension: seeds 1 and 2 were run for both access modes and aggregated with the existing report command. Across the three-seed unit macro summary, no-change RMSE was `0.215637`, context residual was `0.278946`, and ridge was `0.279593`; mean 90% coverage was `0.950309` with coverage error `0.050309`. The context-unavailable aggregate was numerically identical in this slice. Validation-selected abstention retained all units in all six runs.
- Reproduction artifact: `scripts/run_real_celltype_ood_matrix.sh` reruns these six bounded CPU experiments and writes `reports/real_ood_celltype_summary/` plus `reports/real_ood_celltype_unavailable_summary/`.
- Negative/result boundary: this is one exploratory cell-type direction, not a confirmatory cell-type generalization claim. The clean rerun at commit `ca2e2ca` is stored under ignored `reports/real_ood_celltype_tcells/` with a non-dirty manifest.
- Combination boundary: the predeclared CTSD combination command was attempted after the capability audit but stopped before metric generation because the held context had no permitted training control for non-held perturbations. This is recorded as unsupported, not as a model result.
- Synthetic combination verification: the new unit test exercises `leave-combination-out` through delta construction and residual prediction on a control-supported fixture; it is an engineering contract test, not biological evidence.
- Actual verification: the command exited with code 2 and wrote no `benchmark_results.csv`; the new preflight test is included in the full suite.
- Next: design a control-supported combination split or register data with independent controls before attempting combination prediction again.
- Blocker: no donor-resolved or laboratory/platform-diverse dataset is registered; the available PC9 file is only a one-unit-per-seed drug-combination smoke.
- Negative finding: in both access modes, context residual mean RMSE was 0.279184, while no-change mean RMSE was 0.215933. The residual model beat ridge narrowly but remained far worse than the no-change baseline.
- Calibration and abstention finding: mean 90% coverage was 0.950309, so interval coverage was conservative in this direction. Validation-selected abstention retained all test units, so selective RMSE equaled unselective residual RMSE and did not reduce risk.
- Boundary: this closes only the reverse direction of the same two-study smoke. It does not create a confirmatory leave-study benchmark or rescue the method-level claim, because both directions still fail the strongest simple baseline.

### M7 (independent PC9 drug-combination smoke)

- Completed: registered and downloaded `AissaBenevolenskaya2021_PC9_drug` from Zenodo record 10044268. The cached 45,919,115-byte AnnData passed registry checksum validation; SHA-256 is `b15a47195aae031dfcba94c6f7f080f1d7e5c69d46b070d49132ee2a1bb8bb99` and the manifest records CC-BY-4.0 provenance.
- Actual verification: `real-smoke` completed for seeds 0, 1, and 2 and `report` aggregated `reports/real_aissa_summary/`. The held `osimertinib+crizotinib` test had one perturbation-context/GEO unit per seed. Three-seed RMSE was `0.022727 +/- 0.001130` for context residual, additive, ridge, low-rank, context mean, perturbation mean, global mean, and pathway-neighbor; no-change was `0.031277 +/- 0.003340`.
- Calibration/abstention boundary: one test unit makes paired bootstrap inference unavailable (`n_units=1`, CI fields missing). The 80/90/95% coverage estimates were all 0 in this single unit, and validation-only abstention retained no unit; these are descriptive diagnostics, not calibrated population claims.
- Data limitation: `celltype` and `replicate` are empty in the source, so this run cannot support cell-type or donor/replicate generalization claims. The adapter excluded 14,580 cells with `ncounts <= 0` under the manifest's predeclared QC rule.
- Next: use this file only as an independent drug/combination engineering smoke; obtain a second genuinely independent drug/platform study with informative replicate and context controls before any confirmatory combination or external-generalization analysis.
- Blocker: no donor-resolved or laboratory/platform-diverse public dataset is currently registered; GPU execution remains unverified.

### M7 (three-dataset leave-study-out matrix)

- Completed: registered `PapalexiSatija2021_eccite_arrayed_RNA` with verified 52,339,395-byte payload, SHA-256 `7f8b06d92955940c453b7bec5dec879d64c1b2e2667aa5b6f7bb4bbc6665d976`, Zenodo record 10044268 provenance, and CC-BY-4.0 metadata. The source contains THP-1 CRISPR perturbations, explicit controls, and `hto` sample labels; donor/time/dose/laboratory are not reported.
- Actual verification: `real-smoke` completed for seeds 0, 1, and 2 (two held control/sample units per seed), and `reports/real_papalexi_summary/` was generated. The three-seed unit-macro RMSE was `0.052794 +/- 0.002793` for context residual versus `0.049936 +/- 0.003292` for no-change; validation-selected abstention retained zero, zero, and all units across the three seeds.
- Actual verification: `real-study-smoke` held out Papalexi/Satija from the Schraivogel, Datlinger/Bock, and Papalexi three-dataset concatenation, using 64 sorted common genes. Both `context-available` and `context-unavailable` modes completed for seeds 0, 1, and 2; each run evaluated 12 units. Across the available-mode matrix, context residual RMSE was `0.112872` versus no-change `0.108434`; the null guard matched no-change. Mean 90% coverage was `0.993924` with coverage error `0.093924`.
- Reproduction artifact: `scripts/run_real_papalexi_leave_study_matrix.sh` reruns both six-run access-policy matrices and aggregates them into `reports/leave_study_papalexi_summary/` and `reports/leave_study_papalexi_unavailable_summary/`.
- Boundary: the held-out study is independent at the study/data-file level but all files originate from the same scPerturb Zenodo catalogue; this is not a broad confirmatory benchmark. No donor, laboratory, time, dose, or platform claim is supported, and the residual model remains below no-change in this matrix.
- Next: integrate the completed real GRN/capacity artifacts into the final hierarchical statistical and failure-case synthesis without selecting datasets or thresholds on test outcomes.

### M8 (three-dataset OOD capability audit)

- Completed: `real-ood-audit --max-common-genes 64` was rerun on the Schraivogel, Datlinger/Bock, and Papalexi/Satija configurations. It emitted `reports/real_ood_audit_three_study/ood_capability.csv`, JSON, and a revision/seed manifest.
- Actual verification: 186 rows covered all seven required protocol families. 94 rows were both split- and prediction-supported, 90 were constructible but prediction-unsupported because training/calibration delta labels would require evaluation-only controls, and 2 donor rows were split-unsupported due to non-informative donor metadata.
- Boundary: this is a capability/leakage audit and does not claim predictive performance for unsupported rows. Real donor, broad combination, and broad platform generalization remain incomplete; the sparse real GRN check is documented separately as exploratory engineering evidence.

### M7/M8 (four-dataset OOD capability audit)

- Completed: reran `real-ood-audit --max-common-genes 64` with Schraivogel, Datlinger/Bock, Papalexi/Satija, and Aissa/Benevolenskaya configurations.
- Actual verification: `reports/real_ood_audit_four/ood_capability.csv` contains 206 rows across all seven required protocol families. 106 rows are both split- and prediction-supported, 98 are constructible but prediction-unsupported because training/calibration delta labels would require evaluation-only controls, and 2 donor rows are split-pending due to non-informative donor metadata.
- Boundary: the audit does not produce predictive metrics for unsupported rows and does not establish donor, laboratory, platform, or broad combination generalization.

### M8 (four-dataset single-study hierarchical summary)

- Completed: aggregated the 12 registered single-study smoke runs (four datasets, seeds 0--2) without mixing leave-study or capacity estimands.
- Actual verification: dataset-macro RMSE was `0.114615` for context residual, `0.112457` for no-change, `0.114207` for additive, `0.114088` for ridge, and `0.114219` for low-rank. The dataset-macro 90% coverage error was `0.250016`, dominated by the one-unit PC9 combination smoke; it is not a population calibration estimate.
- Statistics extension: added `hierarchical_paired_summary` and `scripts/summarize_hierarchical_results.py`. The script was run on the frozen four-dataset single-study aggregate; it collapses repeated seeds within dataset/unit before paired bootstrap and emits `hierarchical_model_summary.csv` and `hierarchical_paired_bootstrap.csv`. The context residual dataset-macro RMSE was `0.114615` across four datasets versus `0.112457` for no-change; per-dataset paired intervals are missing when the frozen slice has fewer than two units and are retained as missing rather than imputed.
- Dataset-selection sensitivity: added `dataset_selection_sensitivity` and `scripts/summarize_dataset_selection.py`. The actual run emitted `dataset_selection_sensitivity.csv` for the fixed full set and all four leave-one-dataset-out subsets. Context residual was worse than no-change in the full set and three leave-one-out subsets, but improved when Schraivogel was excluded; this is evidence of heterogeneity, not a stable improvement claim. The null-guarded residual has only two contributing datasets and is reported with its observed paired count rather than interpreted as a complete comparison.

### M8 (real perturbation-family predictive smoke)

- Completed: ran the predeclared `leave-perturbation-family-out` protocol with `CRISPR-chromosome-11` held out from all four registered datasets, in both `context-available` and `context-unavailable` modes, with seeds 0--2 and 64 aligned genes.
- Actual verification: each of the six CPU runs completed 27 perturbation-context units and generated benchmark, calibration, selective-risk, failure-case, and manifest artifacts. Aggregates are `reports/real_ood_family_chr11_summary/` and `reports/real_ood_family_chr11_unavail_summary/`.
- Negative finding: in context-available mode, mean unit RMSE was `0.906843` for context residual versus `0.595406` for no-change; in context-unavailable mode it was `0.600620` versus `0.595406`. Global/context/perturbation means were `0.595382`, additive `0.595760`, ridge `0.596982`, and low-rank `0.597098` (available-mode aggregate; the non-context baselines were identical in the unavailable-mode run). The residual model therefore did not exceed the strongest simple baseline.
- Calibration/abstention finding: the available-mode 90% coverage was `0.5301`, `0.5260`, and `0.6209` for seeds 0--2 (coverage errors `0.3699`, `0.3740`, `0.2791`); validation-only abstention and selective-risk outputs are retained in the aggregate artifacts. This is not evidence of calibrated population coverage or effective rejection under this OOD family.
- Boundary: this is an exploratory family-held-out engineering result. `leave-combination-out` remains prediction-unsupported in the four-dataset capability audit, and no donor-resolved, laboratory-held-out, platform-held-out, or cross-species predictive result is claimed.

### M8 (joint new-context/new-perturbation predictive smoke)

- Completed: ran the audit-supported joint split holding out `THP-1|acute-monocytic-leukemia|CRISPR::ETV7` across the four registered files, in both context policies and seeds 0--2, using 64 aligned genes.
- Actual verification: each run evaluated two perturbation-context units and produced complete report artifacts. Aggregates are `reports/real_ood_joint_thp1_etv7_summary/` and `reports/real_ood_joint_thp1_etv7_unavail_summary/`.
- Negative finding: context-available mean RMSE was `0.087575` for context residual versus `0.072525` for no-change; context-unavailable residual RMSE was `0.095856` versus the same no-change value. Low-rank was `0.082415`, additive `0.085827`, and ridge `0.087813` (available-mode aggregate). The null guard matched no-change.
- Calibration boundary: all three 90% intervals covered both units (`coverage=1.0`, coverage error `0.1`), but this is only a two-unit-per-seed descriptive result; it cannot establish population calibration. Validation-only abstention and risk-coverage outputs are retained without test-set threshold selection.
- Boundary: this is exploratory evidence for the joint protocol, not a positive generalization claim. The tiny held-out unit count and shared catalogue provenance limit inference; broader combinations, donor, laboratory, platform, and cross-species validation remain open.
- Reproduction artifact: `scripts/run_real_ood_extended_matrix.sh` was executed successfully and reruns all twelve family/joint access-policy runs plus the four aggregate reports using only the registered cached files.

### M7/M8 (independent SciPlex3 A549 study smoke)

- Completed: registered `SciPlex3_A549_drug` from Zenodo record `14638780` with gzip source checksum `46ab15efd67935dd0064c30113b8e7ad62852771135182e1508037524f66f2e8`, source size 94,199,460 bytes, decompressed checksum `fee952c80b1d09db39872bfce919a467526b08a7e2d455c17653f7993f312c79`, decompressed size 413,658,493 bytes, and CC-BY-4.0 metadata. The registry now verifies both compressed and decompressed payloads and retains resumable source partials after interruption.
- Actual verification: at the time of this SciPlex3 milestone, `dataset validate --registry-dir configs/datasets` validated five manifests; the gzip download/decompression path passed its unit test. The predeclared `scripts/run_real_sciplex3_matrix.sh` completed three `real-smoke` seeds and three-seed leave-study matrices in both context policies. Aggregate outputs are `reports/real_sciplex3_a549_summary/`, `reports/real_leave_study_sciplex3_summary/`, and `reports/real_leave_study_sciplex3_unavailable_summary/`. The registry was later expanded to six manifests with Datlinger/Bock 2021.
- Negative finding: in single-study smoke, context residual RMSE was `0.062603` versus no-change `0.067473`, but context/global/perturbation means were `0.060962`; in leave-study holdout of SciPlex3, context residual RMSE was `0.089500` (available) and `0.066620` (unavailable) versus no-change `0.046456`. Thus the independent study did not support an external-generalization improvement claim.
- Boundary: SciPlex3 has no donor field and is one A549 study/platform; it does not close donor, laboratory, platform, cross-species, or broad combination validation. Its informative replicate/dose/time/plate fields are registered for future split audits, not interpreted as donor evidence.

- Capability audit: the SciPlex3-only audit was also rerun across all eight protocols and both access modes. It emitted 28 rows; no single-dataset leave-study/laboratory/donor/cell-type/family/joint split has a training candidate, and leave-perturbation prediction remains unsupported because the sole A549 context lacks independent training controls after held-out controls are excluded. The audit is committed as data-capability evidence only.

### M7/M8 (refreshed multi-dataset capability audits)

- Completed: reran the four-dataset and complete five-dataset capability matrices after adding laboratory-held-out. The refreshed outputs are `reports/real_ood_audit_four/` and `reports/real_ood_audit_five/`.
- Actual verification: the four-dataset audit contains 208 rows (106 split/prediction-supported, 98 prediction-unsupported, 4 split-pending); the five-dataset audit contains 230 rows (122 split/prediction-supported, 106 prediction-unsupported, 2 split-pending). Both cover eight protocols and both context policies.
- Boundary: these are data-capability and leakage findings only. They do not supply predictive metrics for unsupported rows and do not establish donor, laboratory, platform, or combination generalization.
- Output: `reports/all_registered_single_study_summary/` and the corresponding section in `reports/technical_report.md`.
- Boundary: this remains exploratory, with strong heterogeneity and one-unit inference limitations; it is not a confirmatory pooled claim.

## Required Tasks

The implementation must cover leave-study-out, leave-donor-out, leave-cell-type-out, leave-perturbation-out, leave-perturbation-family-out, leave-combination-out, and joint new-context/new-perturbation protocols, each with explicit `context-available` and `context-unavailable` access policies where applicable.

## Planned Outputs

- `reports/benchmark_results.*`, `reports/calibration_results.*`, `reports/ablation_results.*`, and `reports/failure_cases.*` are generated only by actual runs.
- `reports/technical_report.md` distinguishes actual, exploratory, confirmatory, negative, and unrun work.
- Run manifests record git revision, data checksums, split ID, seed, configuration, software, hardware, resource use, exceptions, and exclusions.
- Current requirement-by-requirement evidence is maintained in `docs/COMPLETION_AUDIT.md`; it deliberately leaves container, GPU, and unavailable metadata strata open.
