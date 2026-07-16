# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.283133 | 0.007182 |       3 |
| context_mean          | 0.284598 | 0.007630 |       3 |
| context_residual      | 0.279184 | 0.028150 |       3 |
| global_mean           | 0.284598 | 0.007630 |       3 |
| low_rank              | 0.285340 | 0.008355 |       3 |
| no_change             | 0.215933 | 0.000000 |       3 |
| null_guarded_residual | 0.215933 | 0.000000 |       3 |
| pathway_neighbor      | 0.284598 | 0.007630 |       3 |
| perturbation_mean     | 0.284598 | 0.007630 |       3 |
| ridge                 | 0.279780 | 0.008795 |       3 |

## RMSE By Dataset

| dataset_id             | model                 |     mean |      std |   count |
|:-----------------------|:----------------------|---------:|---------:|--------:|
| multi_study_real_smoke | additive              | 0.283133 | 0.007182 |       3 |
| multi_study_real_smoke | context_mean          | 0.284598 | 0.007630 |       3 |
| multi_study_real_smoke | context_residual      | 0.279184 | 0.028150 |       3 |
| multi_study_real_smoke | global_mean           | 0.284598 | 0.007630 |       3 |
| multi_study_real_smoke | low_rank              | 0.285340 | 0.008355 |       3 |
| multi_study_real_smoke | no_change             | 0.215933 | 0.000000 |       3 |
| multi_study_real_smoke | null_guarded_residual | 0.215933 | 0.000000 |       3 |
| multi_study_real_smoke | pathway_neighbor      | 0.284598 | 0.007630 |       3 |
| multi_study_real_smoke | perturbation_mean     | 0.284598 | 0.007630 |       3 |
| multi_study_real_smoke | ridge                 | 0.279780 | 0.008795 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.050309.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.279184.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.992908.
Mean no-change RMSE: 0.215933.
Mean oracle-best RMSE: 0.215915.
Mean context-residual RMSE minus no-change RMSE: 0.063252.
Mean null-guarded RMSE minus no-change RMSE: 0.000000.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id             | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:-----------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| multi_study_real_smoke | near_null          |         2 |             282 |        0.007092 |              0.551006 |                0.548532 |                    0.002474 |                        0.004490 |                              0.000523 |                          0.000000 |
| multi_study_real_smoke | null_dominated     |       280 |             282 |        0.992908 |              0.213539 |                0.213539 |                    0.000000 |                        0.000000 |                              0.063700 |                          0.000000 |

## Headroom-Aware Decision Score

This evaluation-only score rewards relative RMSE improvement over no-change only in `response_headroom` units. In `null_dominated` and `near_null` units, it assigns no reward for tiny gains and penalizes models that are worse than no-change.

| model                 |   mean_headroom_aware_utility |   mean_response_gain |   mean_overreach_penalty |   mean_relative_delta_vs_null |   response_headroom_units |   evaluated_units |
|:----------------------|------------------------------:|---------------------:|-------------------------:|------------------------------:|--------------------------:|------------------:|
| additive              |                     -0.376934 |             0.000000 |                 0.376934 |                     -0.376921 |                         0 |               282 |
| context_mean          |                     -0.385139 |             0.000000 |                 0.385139 |                     -0.385136 |                         0 |               282 |
| context_residual      |                     -0.355683 |             0.000000 |                 0.355683 |                     -0.355681 |                         0 |               282 |
| global_mean           |                     -0.385139 |             0.000000 |                 0.385139 |                     -0.385136 |                         0 |               282 |
| low_rank              |                     -0.389079 |             0.000000 |                 0.389079 |                     -0.389068 |                         0 |               282 |
| no_change             |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         0 |               282 |
| null_guarded_residual |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         0 |               282 |
| pathway_neighbor      |                     -0.385139 |             0.000000 |                 0.385139 |                     -0.385136 |                         0 |               282 |
| perturbation_mean     |                     -0.385139 |             0.000000 |                 0.385139 |                     -0.385136 |                         0 |               282 |
| ridge                 |                     -0.358135 |             0.000000 |                 0.358135 |                     -0.358105 |                         0 |               282 |

The report preserves failures and does not imply improvement over baselines.
