# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.622324 | 0.002090 |       3 |
| context_mean          | 0.622086 | 0.002165 |       3 |
| context_residual      | 0.622086 | 0.002293 |       3 |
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
| multi_study_real_smoke | context_residual      | 0.622086 | 0.002293 |       3 |
| multi_study_real_smoke | global_mean           | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | low_rank              | 0.622164 | 0.002213 |       3 |
| multi_study_real_smoke | no_change             | 0.620360 | 0.002413 |       3 |
| multi_study_real_smoke | null_guarded_residual | 0.620360 | 0.002413 |       3 |
| multi_study_real_smoke | pathway_neighbor      | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | perturbation_mean     | 0.622086 | 0.002165 |       3 |
| multi_study_real_smoke | ridge                 | 0.622418 | 0.002091 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.353783.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.622086.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.666667.
Mean no-change RMSE: 0.620360.
Mean oracle-best RMSE: 0.619710.
Mean context-residual RMSE minus no-change RMSE: 0.001726.
Mean null-guarded RMSE minus no-change RMSE: 0.000000.

The report preserves failures and does not imply improvement over baselines.
