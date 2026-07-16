# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 9; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.051598 | 0.001120 |       3 |
| context_mean          | 0.051572 | 0.001146 |       3 |
| context_residual      | 0.052891 | 0.000987 |       3 |
| global_mean           | 0.051572 | 0.001146 |       3 |
| low_rank              | 0.052005 | 0.001266 |       3 |
| no_change             | 0.049936 | 0.002864 |       3 |
| null_guarded_residual | 0.052891 | 0.000987 |       3 |
| pathway_neighbor      | 0.051572 | 0.001146 |       3 |
| perturbation_mean     | 0.051572 | 0.001146 |       3 |
| ridge                 | 0.051911 | 0.001065 |       3 |

## RMSE By Dataset

| dataset_id                            | model                 |     mean |      std |   count |
|:--------------------------------------|:----------------------|---------:|---------:|--------:|
| PapalexiSatija2021_eccite_arrayed_RNA | additive              | 0.051598 | 0.001120 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | context_mean          | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | context_residual      | 0.052891 | 0.000987 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | global_mean           | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | low_rank              | 0.052005 | 0.001266 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | no_change             | 0.049936 | 0.002864 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | null_guarded_residual | 0.052891 | 0.000987 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | pathway_neighbor      | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | perturbation_mean     | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA | ridge                 | 0.051911 | 0.001065 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.036458.
Mean retained fraction at validation-selected threshold: 0.777778.
Mean selective RMSE: 0.052576.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.666667.
Mean no-change RMSE: 0.049936.
Mean oracle-best RMSE: 0.049070.
Mean context-residual RMSE minus no-change RMSE: 0.002956.
Mean null-guarded RMSE minus no-change RMSE: 0.002956.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id                            | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:--------------------------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| PapalexiSatija2021_eccite_arrayed_RNA | near_null          |         1 |               6 |        0.166667 |              0.051583 |                0.049425 |                    0.002159 |                        0.041848 |                             -0.001486 |                         -0.001486 |
| PapalexiSatija2021_eccite_arrayed_RNA | null_dominated     |         4 |               6 |        0.666667 |              0.048190 |                0.048190 |                    0.000000 |                        0.000000 |                              0.005396 |                          0.005396 |
| PapalexiSatija2021_eccite_arrayed_RNA | response_headroom  |         1 |               6 |        0.166667 |              0.055268 |                0.052231 |                    0.003037 |                        0.054953 |                             -0.002365 |                         -0.002365 |

## Headroom-Aware Decision Score

This evaluation-only score rewards relative RMSE improvement over no-change only in `response_headroom` units. In `null_dominated` and `near_null` units, it assigns no reward for tiny gains and penalizes models that are worse than no-change.

| model                 |   mean_headroom_aware_utility |   mean_response_gain |   mean_overreach_penalty |   mean_relative_delta_vs_null |   response_headroom_units |   evaluated_units |
|:----------------------|------------------------------:|---------------------:|-------------------------:|------------------------------:|--------------------------:|------------------:|
| additive              |                     -0.043844 |             0.009159 |                 0.053003 |                     -0.037198 |                         3 |                18 |
| context_mean          |                     -0.043622 |             0.008874 |                 0.052496 |                     -0.036648 |                         3 |                18 |
| context_residual      |                     -0.068280 |             0.007131 |                 0.075411 |                     -0.063478 |                         3 |                18 |
| global_mean           |                     -0.043622 |             0.008874 |                 0.052496 |                     -0.036648 |                         3 |                18 |
| low_rank              |                     -0.050930 |             0.008397 |                 0.059328 |                     -0.045454 |                         3 |                18 |
| no_change             |                     -0.000000 |             0.000000 |                 0.000000 |                     -0.000000 |                         3 |                18 |
| null_guarded_residual |                     -0.068280 |             0.007131 |                 0.075411 |                     -0.063478 |                         3 |                18 |
| pathway_neighbor      |                     -0.043622 |             0.008874 |                 0.052496 |                     -0.036648 |                         3 |                18 |
| perturbation_mean     |                     -0.043622 |             0.008874 |                 0.052496 |                     -0.036648 |                         3 |                18 |
| ridge                 |                     -0.048617 |             0.008773 |                 0.057390 |                     -0.043479 |                         3 |                18 |

The report preserves failures and does not imply improvement over baselines.
