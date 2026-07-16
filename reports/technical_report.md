# Technical Report

## Actual Runs

On 2026-07-16, the synthetic CPU smoke command completed under a leave-study-out, context-available split. It wrote a benchmark table, run manifest, calibration table, paired baseline comparison, failure-case table, and risk-coverage table. The synthetic calibration table now reports 80%, 90%, and 95% nominal conformal intervals under the same output contract used by real-data smoke commands.

Three independently configured synthetic runs were executed with `./scripts/run_synthetic_seeds.sh`. The context residual model had macro RMSE 0.169915, 0.143948, and 0.146497 for seeds 0, 1, and 2, respectively; each run had six perturbation-context units. The paired RMSE difference versus the global-mean baseline was -0.204892 (95% bootstrap CI -0.209285 to -0.200411), -0.206168 (-0.235179 to -0.172167), and -0.212329 (-0.233468 to -0.191848), respectively. These are deterministic synthetic-fixture engineering results, not biological evidence or real-data generalization claims.

On 2026-07-16, `python3 -m perturbshift_uq.cli smoke --config configs/synthetic_grn_smoke.json --output-dir reports/smoke_grn` completed as a synthetic GRN-prior wiring check. The manifest recorded `grn_mapped_edges = 3`, `grn_unmapped_edges = 1`, `grn_strength = 0.2`, and source `synthetic fixture GRN for unit and smoke testing only`; macro RMSE was 0.1735. This validates configuration, edge-list alignment, provenance recording, and optional model plumbing only. It is not a real GRN-prior ablation or biological result.

On 2026-07-16, registered public-data CPU smoke runs were executed on two scPerturb 1.3 Zenodo files from record 10044268. `SchraivogelSteinmetz2020_TAP_SCREEN_chr11` was fetched with SHA-256 `3fa86ab3ff23232da931e8adebb38c985c906982b8a84e83ddba96557c14cd61` and expected size 21,815,981 bytes. `DatlingerBock2017_TCR_CRISPR` was fetched with SHA-256 `2ee8b95ef1b2567ce5cbf83fc3a20bf4318f32dc007e1228f064fe428125f7da` and expected size 39,085,166 bytes. Both files were downloaded through the dataset registry with size and checksum verification.

The Schraivogel smoke configuration used one K562 CRISPR chromosome 11 slice, first 512 deposited genes, at most 100 cells per perturbation-replicate, control-only context construction, and a fixed leave-perturbation-out split for `CTSD_+_1784725.23-P1P2`. The Datlinger/Bock smoke configuration used a Jurkat/T cell CRISPR screen, `perturbation_2` as stimulated/unstimulated context, first 512 deposited genes, all cells for the included perturbation-replicate groups, and a fixed leave-perturbation-out split for `Tcrlibrary_REL_2`. Both configurations were run for seeds 0, 1, and 2, then aggregated with `python3 -m perturbshift_uq.cli report`.

The six public-data smoke runs wrote per-run manifests under ignored `reports/real_*` directories. The aggregate machine-readable outputs are `reports/benchmark_results.csv`, `reports/calibration_results.csv`, `reports/ablation_results.csv`, `reports/selective_risk_results.csv`, `reports/failure_cases.csv`, and `reports/run_manifests.json`.

On 2026-07-16, a bounded two-dataset leave-study-out smoke was executed using the same registered AnnData files. The command selected the exact intersection of deposited `var_names` across both files and used the first 78 sorted shared genes. `SchraivogelSteinmetz2020` was held out as the test study; Datlinger/Bock controls and perturbed units were used for fitting and calibration. In `context-available` mode, held-out Schraivogel control cells were used only for held-out context representation and test delta construction, never for fitting baselines, residual parameters, calibration quantiles, or abstention thresholds. The run completed for seeds 0, 1, and 2 and wrote aggregate files under `reports/leave_study_smoke_summary/`.

The same bounded leave-study smoke was also executed in `context-unavailable` mode for seeds 0, 1, and 2. In this mode, held-out controls were used only offline to compute the test delta labels; the model and context encoder received only training-study controls. Aggregate outputs were written to `reports/leave_study_unavailable_smoke_summary/`.

## Confirmatory Results

None. The current public-data runs are bounded smoke tests and are not confirmatory external-generalization evidence.

## Exploratory Results

Across the six dataset-seed smoke units, context residual macro RMSE was 0.191470 +/- 0.148582. The no-change baseline had lower RMSE at 0.184308 +/- 0.141919. Ridge RMSE was 0.190857 +/- 0.147152, additive RMSE was 0.191252 +/- 0.148106, and low-rank RMSE was 0.191072 +/- 0.148395. Thus, in the current bounded smoke runs, the main residual model did not improve over the strongest simple baseline.

The mean 90% prediction-interval coverage error across the six public-data smoke runs was 0.030111. The validation-selected abstention threshold retained all test units in every seed, so selective risk was identical to the residual model test RMSE and did not demonstrate risk reduction.

By dataset, residual RMSE was 0.327098 +/- 0.002471 versus no-change 0.313858 +/- 0.001450 for Schraivogel, and 0.055842 +/- 0.000428 versus no-change 0.054757 +/- 0.000000 for Datlinger/Bock. Mean 90% coverage error was 0.024023 for Schraivogel and 0.036198 for Datlinger/Bock. The validation-selected abstention threshold retained all test units in every seed for both datasets, so selective risk was identical to residual model test RMSE and did not demonstrate risk reduction.

Paired bootstrap comparisons are unit-level exploratory summaries with only two held-out perturbation-replicate units per seed in Schraivogel and eleven units per seed in Datlinger/Bock. The residual model was worse than no-change in every public-data seed. These confidence intervals are recorded for auditability, not as a general biological conclusion.

In the bounded leave-study-out smoke, context residual mean RMSE across three seeds was 1.051514 +/- 0.015467. No-change mean RMSE was 0.620360 +/- 0.002413; global mean and context mean were both 0.622086 +/- 0.002165; low-rank was 0.622164 +/- 0.002213; additive was 0.622324 +/- 0.002090; ridge was 0.622418 +/- 0.002091. The residual model was worse than every simple baseline in this setting. Mean 90% interval coverage was 0.480215, so the mean 90% coverage error was 0.419785. The validation-selected abstention threshold retained zero test units in all three seeds, making selective RMSE undefined rather than improved.

In the context-unavailable leave-study-out smoke, context residual mean RMSE was 0.622086 +/- 0.002293. This tied global/context mean within smoke precision and remained worse than no-change at 0.620360 +/- 0.002413. Mean 90% coverage error was 0.353783. The validation-selected abstention threshold retained all test units, so selective RMSE equaled unselective residual RMSE and did not reduce risk.

## Negative Results and Limitations

The single-study public-data smoke results are negative for the main residual model versus no-change on RMSE, and abstention did not reduce risk because no test unit was rejected. The bounded context-available leave-study-out smoke is also negative: residual RMSE was worse than all simple baselines, conformal intervals under-covered, and validation-selected abstention rejected every test unit. The bounded context-unavailable leave-study-out smoke is negative as well: residual RMSE remained worse than no-change and abstention retained every test unit. These negative results are retained in `reports/benchmark_report.md`, `reports/leave_study_smoke_summary/benchmark_report.md`, `reports/leave_study_unavailable_smoke_summary/benchmark_report.md`, and the machine-readable report tables.

The runs use two small cell-line dataset slices, one held-out perturbation per single-study dataset, and one two-dataset leave-study direction over only 78 shared genes. They cannot support claims about leave-donor-out, leave-cell-type-out, laboratory, cross-platform, cross-species, drug, or combination-perturbation generalization, and the leave-study result is not a broad confirmatory benchmark. GPU backend, real external GRN-prior ablations, pathway enrichment, larger multi-study real-data analysis, and distributional single-cell outcomes remain unimplemented or unrun. See `LIMITATIONS.md`.
