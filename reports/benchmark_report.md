# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 3; datasets: 1.

## RMSE Across Seeds

| model             |     mean |      std |   count |
|:------------------|---------:|---------:|--------:|
| additive          | 0.326447 | 0.002367 |       3 |
| context_mean      | 0.327127 | 0.002362 |       3 |
| context_residual  | 0.327098 | 0.002471 |       3 |
| global_mean       | 0.327127 | 0.002362 |       3 |
| low_rank          | 0.326528 | 0.002658 |       3 |
| no_change         | 0.313858 | 0.001450 |       3 |
| pathway_neighbor  | 0.327127 | 0.002362 |       3 |
| perturbation_mean | 0.327127 | 0.002362 |       3 |
| ridge             | 0.325180 | 0.002458 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.024023.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.327098.

The report preserves failures and does not imply improvement over baselines.
