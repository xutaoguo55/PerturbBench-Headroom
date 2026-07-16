# Technical Report

## Actual Runs

On 2026-07-16, `python3 -m perturbshift_uq.cli smoke --output-dir reports/smoke` completed on the deterministic synthetic fixture under a leave-study-out, context-available split. It produced `benchmark_results.csv` and `benchmark_manifest.json`. The observed macro RMSE was 0.1649 for the context residual model. This is an engineering smoke result only and is not evidence of biological generalization or superiority over baselines.

## Confirmatory Results

None. No registered public dataset has been downloaded or evaluated.

## Exploratory Results

None.

## Negative Results and Limitations

No model-versus-baseline comparison has been run. GPU backend, GRN prior, real-data adapter, statistical bootstrap, ablations, and distributional single-cell outcomes remain unimplemented or unrun. See `LIMITATIONS.md`.
