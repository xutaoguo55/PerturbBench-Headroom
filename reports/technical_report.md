# Technical Report

## Actual Runs

On 2026-07-16, the synthetic CPU smoke command completed under a leave-study-out, context-available split. It wrote a benchmark table, run manifest, calibration table, paired baseline comparison, failure-case table, and risk-coverage table.

Three independently configured synthetic runs were executed with `./scripts/run_synthetic_seeds.sh`. The context residual model had macro RMSE 0.169915, 0.143948, and 0.146497 for seeds 0, 1, and 2, respectively; each run had six perturbation-context units. The paired RMSE difference versus the global-mean baseline was -0.204892 (95% bootstrap CI -0.209285 to -0.200411), -0.206168 (-0.235179 to -0.172167), and -0.212329 (-0.233468 to -0.191848), respectively. These are deterministic synthetic-fixture engineering results, not biological evidence or real-data generalization claims.

On 2026-07-16, a registered public-data CPU smoke run was executed on `SchraivogelSteinmetz2020_TAP_SCREEN_chr11`, a scPerturb 1.3 Zenodo file from record 10044268. The file was fetched through the dataset registry with exact SHA-256 `3fa86ab3ff23232da931e8adebb38c985c906982b8a84e83ddba96557c14cd61` and expected size 21,815,981 bytes. The smoke configuration used one K562 CRISPR chromosome 11 slice, first 512 deposited genes, at most 100 cells per perturbation-replicate, control-only context construction, and a fixed leave-perturbation-out split for `CTSD_+_1784725.23-P1P2`. Runs were executed for seeds 0, 1, and 2, then aggregated with `python3 -m perturbshift_uq.cli report`.

The three public-data smoke runs wrote per-run manifests under `reports/real_schraivogel_chr11_seed0`, `reports/real_schraivogel_chr11_seed1`, and `reports/real_schraivogel_chr11_seed2`. The aggregate machine-readable outputs are `reports/benchmark_results.csv`, `reports/calibration_results.csv`, `reports/ablation_results.csv`, `reports/selective_risk_results.csv`, `reports/failure_cases.csv`, and `reports/run_manifests.json`.

## Confirmatory Results

None. The current public-data run is a bounded single-study smoke test and is not confirmatory external-generalization evidence.

## Exploratory Results

For the registered public-data smoke configuration, context residual macro RMSE across seeds was 0.327098 +/- 0.002471. The no-change baseline had lower RMSE at 0.313858 +/- 0.001450. Ridge RMSE was 0.325180 +/- 0.002458, additive RMSE was 0.326447 +/- 0.002367, and low-rank RMSE was 0.326528 +/- 0.002658. Thus, in this bounded smoke run, the main residual model did not improve over the strongest simple baseline.

The mean 90% prediction-interval coverage error was 0.024023. The validation-selected abstention threshold retained all test units in every seed, so selective risk was identical to the residual model test RMSE and did not demonstrate risk reduction.

Paired bootstrap comparisons are unit-level exploratory summaries with only two held-out perturbation-replicate units per seed. The residual model was worse than no-change in each seed by RMSE differences of +0.011942, +0.013247, and +0.014530. These small-unit confidence intervals are recorded for auditability, not as a general biological conclusion.

## Negative Results and Limitations

The first public-data smoke result is negative for the main residual model versus no-change on RMSE, and abstention did not reduce risk because no test unit was rejected. This negative result is retained in `reports/benchmark_report.md` and the machine-readable report tables.

The run uses one single-study K562 dataset slice and one held-out perturbation. It cannot support claims about leave-study-out, leave-donor-out, leave-cell-type-out, laboratory, cross-platform, cross-species, drug, or combination-perturbation generalization. GPU backend, GRN prior, pathway enrichment, multi-study real-data analysis, and distributional single-cell outcomes remain unimplemented or unrun. See `LIMITATIONS.md`.
