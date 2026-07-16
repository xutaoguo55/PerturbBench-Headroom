# Technical Report

## Actual Runs

On 2026-07-16, the synthetic CPU smoke command completed under a leave-study-out, context-available split. It wrote a benchmark table, run manifest, calibration table, paired baseline comparison, failure-case table, and risk-coverage table.

Three independently configured synthetic runs were executed with `./scripts/run_synthetic_seeds.sh`. The context residual model had macro RMSE 0.169915, 0.143948, and 0.146497 for seeds 0, 1, and 2, respectively; each run had six perturbation-context units. The paired RMSE difference versus the global-mean baseline was -0.204892 (95% bootstrap CI -0.209285 to -0.200411), -0.206168 (-0.235179 to -0.172167), and -0.212329 (-0.233468 to -0.191848), respectively. These are deterministic synthetic-fixture engineering results, not biological evidence or real-data generalization claims.

## Confirmatory Results

None. No registered public dataset has been downloaded or evaluated.

## Exploratory Results

None.

## Negative Results and Limitations

No public-data model-versus-baseline comparison has been run. The real-data AnnData adapter, paired bootstrap, failure-case output, and synthetic ablation path now exist, but GPU backend, GRN prior, real-data analysis, and distributional single-cell outcomes remain unimplemented or unrun. See `LIMITATIONS.md`.
