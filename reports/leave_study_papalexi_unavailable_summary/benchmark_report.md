# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.117672 | 0.005424 |       3 |
| context_mean          | 0.113838 | 0.004445 |       3 |
| context_residual      | 0.130452 | 0.007029 |       3 |
| global_mean           | 0.113838 | 0.004445 |       3 |
| low_rank              | 0.116987 | 0.005226 |       3 |
| no_change             | 0.108434 | 0.003782 |       3 |
| null_guarded_residual | 0.108434 | 0.003782 |       3 |
| pathway_neighbor      | 0.113838 | 0.004445 |       3 |
| perturbation_mean     | 0.113838 | 0.004445 |       3 |
| ridge                 | 0.119873 | 0.006047 |       3 |

## RMSE By Dataset

| dataset_id             | model                 |     mean |      std |   count |
|:-----------------------|:----------------------|---------:|---------:|--------:|
| multi_study_real_smoke | additive              | 0.117672 | 0.005424 |       3 |
| multi_study_real_smoke | context_mean          | 0.113838 | 0.004445 |       3 |
| multi_study_real_smoke | context_residual      | 0.130452 | 0.007029 |       3 |
| multi_study_real_smoke | global_mean           | 0.113838 | 0.004445 |       3 |
| multi_study_real_smoke | low_rank              | 0.116987 | 0.005226 |       3 |
| multi_study_real_smoke | no_change             | 0.108434 | 0.003782 |       3 |
| multi_study_real_smoke | null_guarded_residual | 0.108434 | 0.003782 |       3 |
| multi_study_real_smoke | pathway_neighbor      | 0.113838 | 0.004445 |       3 |
| multi_study_real_smoke | perturbation_mean     | 0.113838 | 0.004445 |       3 |
| multi_study_real_smoke | ridge                 | 0.119873 | 0.006047 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.093924.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.130452.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.944444.
Mean no-change RMSE: 0.108434.
Mean oracle-best RMSE: 0.108376.
Mean context-residual RMSE minus no-change RMSE: 0.022018.
Mean null-guarded RMSE minus no-change RMSE: 0.000000.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id             | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:-----------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| multi_study_real_smoke | near_null          |         2 |              36 |        0.055556 |              0.177902 |                0.176864 |                    0.001038 |                        0.005888 |                              0.007270 |                          0.000000 |
| multi_study_real_smoke | null_dominated     |        34 |              36 |        0.944444 |              0.104348 |                0.104348 |                    0.000000 |                        0.000000 |                              0.022886 |                          0.000000 |

## Headroom-Aware Decision Score

This evaluation-only score rewards relative RMSE improvement over no-change only in `response_headroom` units. In `null_dominated` and `near_null` units, it assigns no reward for tiny gains and penalizes models that are worse than no-change.

| model                 |   mean_headroom_aware_utility |   mean_response_gain |   mean_overreach_penalty |   mean_relative_delta_vs_null |   response_headroom_units |   evaluated_units |
|:----------------------|------------------------------:|---------------------:|-------------------------:|------------------------------:|--------------------------:|------------------:|
| additive              |                     -0.098556 |             0.000000 |                 0.098556 |                     -0.098556 |                         0 |                36 |
| context_mean          |                     -0.056489 |             0.000000 |                 0.056489 |                     -0.056469 |                         0 |                36 |
| context_residual      |                     -0.234383 |             0.000000 |                 0.234383 |                     -0.234383 |                         0 |                36 |
| global_mean           |                     -0.056489 |             0.000000 |                 0.056489 |                     -0.056469 |                         0 |                36 |
| low_rank              |                     -0.091456 |             0.000000 |                 0.091456 |                     -0.091150 |                         0 |                36 |
| no_change             |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         0 |                36 |
| null_guarded_residual |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         0 |                36 |
| pathway_neighbor      |                     -0.056489 |             0.000000 |                 0.056489 |                     -0.056469 |                         0 |                36 |
| perturbation_mean     |                     -0.056489 |             0.000000 |                 0.056489 |                     -0.056469 |                         0 |                36 |
| ridge                 |                     -0.122333 |             0.000000 |                 0.122333 |                     -0.122229 |                         0 |                36 |

The report preserves failures and does not imply improvement over baselines.
