# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.071168 | 0.001085 |       3 |
| context_mean          | 0.074274 | 0.000696 |       3 |
| context_residual      | 0.086004 | 0.003960 |       3 |
| global_mean           | 0.070446 | 0.001603 |       3 |
| low_rank              | 0.070482 | 0.001254 |       3 |
| no_change             | 0.058897 | 0.000220 |       3 |
| null_guarded_residual | 0.058897 | 0.000220 |       3 |
| pathway_neighbor      | 0.070446 | 0.001603 |       3 |
| perturbation_mean     | 0.070446 | 0.001603 |       3 |
| ridge                 | 0.074014 | 0.001105 |       3 |

## RMSE By Dataset

| dataset_id             | model                 |     mean |      std |   count |
|:-----------------------|:----------------------|---------:|---------:|--------:|
| multi_study_real_smoke | additive              | 0.071168 | 0.001085 |       3 |
| multi_study_real_smoke | context_mean          | 0.074274 | 0.000696 |       3 |
| multi_study_real_smoke | context_residual      | 0.086004 | 0.003960 |       3 |
| multi_study_real_smoke | global_mean           | 0.070446 | 0.001603 |       3 |
| multi_study_real_smoke | low_rank              | 0.070482 | 0.001254 |       3 |
| multi_study_real_smoke | no_change             | 0.058897 | 0.000220 |       3 |
| multi_study_real_smoke | null_guarded_residual | 0.058897 | 0.000220 |       3 |
| multi_study_real_smoke | pathway_neighbor      | 0.070446 | 0.001603 |       3 |
| multi_study_real_smoke | perturbation_mean     | 0.070446 | 0.001603 |       3 |
| multi_study_real_smoke | ridge                 | 0.074014 | 0.001105 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.094141.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.086004.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.965278.
Mean no-change RMSE: 0.058897.
Mean oracle-best RMSE: 0.058833.
Mean context-residual RMSE minus no-change RMSE: 0.027107.
Mean null-guarded RMSE minus no-change RMSE: 0.000000.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id             | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:-----------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| multi_study_real_smoke | near_null          |        10 |             288 |        0.034722 |              0.087706 |                0.085880 |                    0.001826 |                        0.021764 |                              0.017060 |                          0.000000 |
| multi_study_real_smoke | null_dominated     |       278 |             288 |        0.965278 |              0.057861 |                0.057861 |                    0.000000 |                        0.000000 |                              0.027469 |                          0.000000 |

## Headroom-Aware Decision Score

This evaluation-only score rewards relative RMSE improvement over no-change only in `response_headroom` units. In `null_dominated` and `near_null` units, it assigns no reward for tiny gains and penalizes models that are worse than no-change.

| model                 |   mean_headroom_aware_utility |   mean_response_gain |   mean_overreach_penalty |   mean_relative_delta_vs_null |   response_headroom_units |   evaluated_units |
|:----------------------|------------------------------:|---------------------:|-------------------------:|------------------------------:|--------------------------:|------------------:|
| additive              |                     -0.236776 |             0.000000 |                 0.236776 |                     -0.236504 |                         0 |               288 |
| context_mean          |                     -0.297555 |             0.000000 |                 0.297555 |                     -0.296974 |                         0 |               288 |
| context_residual      |                     -0.522146 |             0.000000 |                 0.522146 |                     -0.522047 |                         0 |               288 |
| global_mean           |                     -0.222158 |             0.000000 |                 0.222158 |                     -0.222158 |                         0 |               288 |
| low_rank              |                     -0.222011 |             0.000000 |                 0.222011 |                     -0.222011 |                         0 |               288 |
| no_change             |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         0 |               288 |
| null_guarded_residual |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         0 |               288 |
| pathway_neighbor      |                     -0.222158 |             0.000000 |                 0.222158 |                     -0.222158 |                         0 |               288 |
| perturbation_mean     |                     -0.222158 |             0.000000 |                 0.222158 |                     -0.222158 |                         0 |               288 |
| ridge                 |                     -0.291219 |             0.000000 |                 0.291219 |                     -0.290858 |                         0 |               288 |

The report preserves failures and does not imply improvement over baselines.
