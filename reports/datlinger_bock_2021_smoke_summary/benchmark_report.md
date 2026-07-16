# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.044115 | 0.000529 |       3 |
| context_mean          | 0.043900 | 0.000562 |       3 |
| context_residual      | 0.044362 | 0.000725 |       3 |
| global_mean           | 0.045957 | 0.000438 |       3 |
| low_rank              | 0.044136 | 0.000790 |       3 |
| no_change             | 0.046915 | 0.000248 |       3 |
| null_guarded_residual | 0.046915 | 0.000248 |       3 |
| pathway_neighbor      | 0.045957 | 0.000438 |       3 |
| perturbation_mean     | 0.045957 | 0.000438 |       3 |
| ridge                 | 0.043920 | 0.000541 |       3 |

## RMSE By Dataset

| dataset_id                   | model                 |     mean |      std |   count |
|:-----------------------------|:----------------------|---------:|---------:|--------:|
| DatlingerBock2021_TCR_CRISPR | additive              | 0.044115 | 0.000529 |       3 |
| DatlingerBock2021_TCR_CRISPR | context_mean          | 0.043900 | 0.000562 |       3 |
| DatlingerBock2021_TCR_CRISPR | context_residual      | 0.044362 | 0.000725 |       3 |
| DatlingerBock2021_TCR_CRISPR | global_mean           | 0.045957 | 0.000438 |       3 |
| DatlingerBock2021_TCR_CRISPR | low_rank              | 0.044136 | 0.000790 |       3 |
| DatlingerBock2021_TCR_CRISPR | no_change             | 0.046915 | 0.000248 |       3 |
| DatlingerBock2021_TCR_CRISPR | null_guarded_residual | 0.046915 | 0.000248 |       3 |
| DatlingerBock2021_TCR_CRISPR | pathway_neighbor      | 0.045957 | 0.000438 |       3 |
| DatlingerBock2021_TCR_CRISPR | perturbation_mean     | 0.045957 | 0.000438 |       3 |
| DatlingerBock2021_TCR_CRISPR | ridge                 | 0.043920 | 0.000541 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.036849.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.044362.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.000000.
Mean no-change RMSE: 0.046915.
Mean oracle-best RMSE: 0.043708.
Mean context-residual RMSE minus no-change RMSE: -0.002553.
Mean null-guarded RMSE minus no-change RMSE: 0.000000.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id                   | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:-----------------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| DatlingerBock2021_TCR_CRISPR | near_null          |         8 |              24 |        0.333333 |              0.045975 |                0.044364 |                    0.001610 |                        0.034813 |                             -0.001203 |                          0.000000 |
| DatlingerBock2021_TCR_CRISPR | response_headroom  |        16 |              24 |        0.666667 |              0.047386 |                0.043380 |                    0.004006 |                        0.083917 |                             -0.003228 |                          0.000000 |

## Headroom-Aware Decision Score

This evaluation-only score rewards relative RMSE improvement over no-change only in `response_headroom` units. In `null_dominated` and `near_null` units, it assigns no reward for tiny gains and penalizes models that are worse than no-change.

| model                 |   mean_headroom_aware_utility |   mean_response_gain |   mean_overreach_penalty |   mean_relative_delta_vs_null |   response_headroom_units |   evaluated_units |
|:----------------------|------------------------------:|---------------------:|-------------------------:|------------------------------:|--------------------------:|------------------:|
| additive              |                      0.048939 |             0.048939 |                 0.000000 |                      0.058957 |                        16 |                24 |
| context_mean          |                      0.053203 |             0.053203 |                 0.000000 |                      0.063357 |                        16 |                24 |
| context_residual      |                      0.045118 |             0.045118 |                 0.000000 |                      0.053890 |                        16 |                24 |
| global_mean           |                      0.017881 |             0.019002 |                 0.001328 |                      0.020075 |                        16 |                24 |
| low_rank              |                      0.050946 |             0.051424 |                 0.000477 |                      0.057550 |                        16 |                24 |
| no_change             |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                        16 |                24 |
| null_guarded_residual |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                        16 |                24 |
| pathway_neighbor      |                      0.017881 |             0.019002 |                 0.001328 |                      0.020075 |                        16 |                24 |
| perturbation_mean     |                      0.017881 |             0.019002 |                 0.001328 |                      0.020075 |                        16 |                24 |
| ridge                 |                      0.052694 |             0.052694 |                 0.000000 |                      0.062802 |                        16 |                24 |

The report preserves failures and does not imply improvement over baselines.
