# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 6; datasets: 2.

## RMSE Across Seeds

| model             |     mean |      std |   count |
|:------------------|---------:|---------:|--------:|
| additive          | 0.191252 | 0.148106 |       6 |
| context_mean      | 0.191861 | 0.148185 |       6 |
| context_residual  | 0.191470 | 0.148582 |       6 |
| global_mean       | 0.191184 | 0.148926 |       6 |
| low_rank          | 0.191072 | 0.148395 |       6 |
| no_change         | 0.184308 | 0.141919 |       6 |
| pathway_neighbor  | 0.191184 | 0.148926 |       6 |
| perturbation_mean | 0.191184 | 0.148926 |       6 |
| ridge             | 0.190857 | 0.147152 |       6 |

## RMSE By Dataset

| dataset_id                                | model             |     mean |      std |   count |
|:------------------------------------------|:------------------|---------:|---------:|--------:|
| DatlingerBock2017_TCR_CRISPR              | additive          | 0.056057 | 0.000375 |       3 |
| DatlingerBock2017_TCR_CRISPR              | context_mean      | 0.056595 | 0.000438 |       3 |
| DatlingerBock2017_TCR_CRISPR              | context_residual  | 0.055842 | 0.000428 |       3 |
| DatlingerBock2017_TCR_CRISPR              | global_mean       | 0.055241 | 0.000176 |       3 |
| DatlingerBock2017_TCR_CRISPR              | low_rank          | 0.055616 | 0.000465 |       3 |
| DatlingerBock2017_TCR_CRISPR              | no_change         | 0.054757 | 0.000000 |       3 |
| DatlingerBock2017_TCR_CRISPR              | pathway_neighbor  | 0.055241 | 0.000176 |       3 |
| DatlingerBock2017_TCR_CRISPR              | perturbation_mean | 0.055241 | 0.000176 |       3 |
| DatlingerBock2017_TCR_CRISPR              | ridge             | 0.056534 | 0.000496 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | additive          | 0.326447 | 0.002367 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | context_mean      | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | context_residual  | 0.327098 | 0.002471 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | global_mean       | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | low_rank          | 0.326528 | 0.002658 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | no_change         | 0.313858 | 0.001450 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | pathway_neighbor  | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | perturbation_mean | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | ridge             | 0.325180 | 0.002458 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.030111.
Mean retained fraction at validation-selected threshold: 1.000000.
Mean selective RMSE: 0.191470.

The report preserves failures and does not imply improvement over baselines.
