# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.622324 | 0.002090 |       3 |
| context_mean          | 0.622086 | 0.002165 |       3 |
| context_residual      | 1.051514 | 0.015467 |       3 |
| global_mean           | 0.622086 | 0.002165 |       3 |
| low_rank              | 0.622164 | 0.002213 |       3 |
| no_change             | 0.620360 | 0.002413 |       3 |
| null_guarded_residual | 0.620360 | 0.002413 |       3 |
| pathway_neighbor      | 0.622086 | 0.002165 |       3 |
| perturbation_mean     | 0.622086 | 0.002165 |       3 |
| ridge                 | 0.622418 | 0.002091 |       3 |

## RMSE By Dataset

| dataset_id             | model                 |     mean |      std |   count |
|:-----------------------|:----------------------|---------:|---------:|--------:|
| multi_study_real_smoke | additive              | 0.622324 | 0.002090 |       3 |
| multi_study_real_smoke | context_mean          | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | context_residual      | 1.051514 | 0.015467 |       3 |
| multi_study_real_smoke | global_mean           | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | low_rank              | 0.622164 | 0.002213 |       3 |
| multi_study_real_smoke | no_change             | 0.620360 | 0.002413 |       3 |
| multi_study_real_smoke | null_guarded_residual | 0.620360 | 0.002413 |       3 |
| multi_study_real_smoke | pathway_neighbor      | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | perturbation_mean     | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | ridge                 | 0.622418 | 0.002091 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.419785.
Mean retained fraction at validation-selected threshold: 0.000000.
Mean selective RMSE: nan.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.716049.
Mean no-change RMSE: 0.620360.
Mean oracle-best RMSE: 0.619888.
Mean context-residual RMSE minus no-change RMSE: 0.431154.
Mean null-guarded RMSE minus no-change RMSE: 0.000000.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id             | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:-----------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| multi_study_real_smoke | near_null          |        23 |              81 |        0.283951 |              0.673046 |                0.671384 |                    0.001662 |                        0.003248 |                              0.383667 |                          0.000000 |
| multi_study_real_smoke | null_dominated     |        58 |              81 |        0.716049 |              0.599467 |                0.599467 |                    0.000000 |                        0.000000 |                              0.449985 |                          0.000000 |

The report preserves failures and does not imply improvement over baselines.
