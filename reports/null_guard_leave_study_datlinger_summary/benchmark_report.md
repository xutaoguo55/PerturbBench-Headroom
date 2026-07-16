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

The report preserves failures and does not imply improvement over baselines.
