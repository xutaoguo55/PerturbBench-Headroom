# Generated Benchmark Report

This report contains executed bounded real-data smoke runs. It is exploratory, not confirmatory external-generalization evidence.

Runs: 12; datasets: 4.

## RMSE Across Seeds

| model                 |     mean |      std |   count |
|:----------------------|---------:|---------:|--------:|
| additive              | 0.114207 | 0.128687 |      12 |
| context_mean          | 0.114505 | 0.128930 |      12 |
| context_residual      | 0.114615 | 0.128852 |      12 |
| global_mean           | 0.114167 | 0.129097 |      12 |
| low_rank              | 0.114219 | 0.128726 |      12 |
| no_change             | 0.112457 | 0.121811 |      12 |
| null_guarded_residual | 0.042035 | 0.012072 |       6 |
| pathway_neighbor      | 0.114167 | 0.129097 |      12 |
| perturbation_mean     | 0.114167 | 0.129097 |      12 |
| ridge                 | 0.114088 | 0.128017 |      12 |

## RMSE By Dataset

| dataset_id                                | model                 |     mean |      std |   count |
|:------------------------------------------|:----------------------|---------:|---------:|--------:|
| AissaBenevolenskaya2021_PC9_drug          | additive              | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | context_mean          | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | context_residual      | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | global_mean           | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | low_rank              | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | no_change             | 0.031277 | 0.003340 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | null_guarded_residual | 0.031277 | 0.003340 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | pathway_neighbor      | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | perturbation_mean     | 0.022727 | 0.001130 |       3 |
| AissaBenevolenskaya2021_PC9_drug          | ridge                 | 0.022727 | 0.001130 |       3 |
| DatlingerBock2017_TCR_CRISPR              | additive              | 0.056057 | 0.000375 |       3 |
| DatlingerBock2017_TCR_CRISPR              | context_mean          | 0.056595 | 0.000438 |       3 |
| DatlingerBock2017_TCR_CRISPR              | context_residual      | 0.055842 | 0.000428 |       3 |
| DatlingerBock2017_TCR_CRISPR              | global_mean           | 0.055241 | 0.000176 |       3 |
| DatlingerBock2017_TCR_CRISPR              | low_rank              | 0.055616 | 0.000465 |       3 |
| DatlingerBock2017_TCR_CRISPR              | no_change             | 0.054757 | 0.000000 |       3 |
| DatlingerBock2017_TCR_CRISPR              | pathway_neighbor      | 0.055241 | 0.000176 |       3 |
| DatlingerBock2017_TCR_CRISPR              | perturbation_mean     | 0.055241 | 0.000176 |       3 |
| DatlingerBock2017_TCR_CRISPR              | ridge                 | 0.056534 | 0.000496 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | additive              | 0.051598 | 0.001120 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | context_mean          | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | context_residual      | 0.052794 | 0.002437 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | global_mean           | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | low_rank              | 0.052005 | 0.001266 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | no_change             | 0.049936 | 0.002864 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | null_guarded_residual | 0.052794 | 0.002437 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | pathway_neighbor      | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | perturbation_mean     | 0.051572 | 0.001146 |       3 |
| PapalexiSatija2021_eccite_arrayed_RNA     | ridge                 | 0.051911 | 0.001065 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | additive              | 0.326447 | 0.002367 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | context_mean          | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | context_residual      | 0.327098 | 0.002471 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | global_mean           | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | low_rank              | 0.326528 | 0.002658 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | no_change             | 0.313858 | 0.001450 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | pathway_neighbor      | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | perturbation_mean     | 0.327127 | 0.002362 |       3 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | ridge                 | 0.325180 | 0.002458 |       3 |

## Calibration And Abstention

Mean 90% coverage error: 0.250016.
Mean retained fraction at validation-selected threshold: 0.583333.
Mean selective RMSE: 0.171316.

## Null Dominance And Headroom

Fraction of benchmark units where no-change is the oracle-best model: 0.687500.
Mean no-change RMSE: 0.085074.
Mean oracle-best RMSE: 0.084014.
Mean context-residual RMSE minus no-change RMSE: 0.002224.
Mean null-guarded RMSE minus no-change RMSE: 0.001906.

## Headroom Strata

Headroom strata use oracle RMSE only as a diagnostic: `null_dominated` means no-change is oracle-best; `near_null` means a non-null model is oracle-best but improves no-change by less than 5% relative RMSE; `response_headroom` means the oracle relative improvement is at least 5%.

| dataset_id                                | headroom_stratum   |   n_units |   dataset_units |   unit_fraction |   mean_no_change_rmse |   mean_oracle_best_rmse |   mean_oracle_headroom_rmse |   mean_oracle_relative_headroom |   mean_context_residual_delta_vs_null |   mean_null_guarded_delta_vs_null |
|:------------------------------------------|:-------------------|----------:|----------------:|----------------:|----------------------:|------------------------:|----------------------------:|--------------------------------:|--------------------------------------:|----------------------------------:|
| AissaBenevolenskaya2021_PC9_drug          | response_headroom  |         3 |               3 |        1.000000 |              0.031277 |                0.022727 |                    0.008550 |                        0.268629 |                             -0.008550 |                          0.000000 |
| DatlingerBock2017_TCR_CRISPR              | near_null          |         8 |              33 |        0.242424 |              0.065128 |                0.063859 |                    0.001269 |                        0.022063 |                             -0.000041 |                        nan        |
| DatlingerBock2017_TCR_CRISPR              | null_dominated     |        23 |              33 |        0.696970 |              0.049710 |                0.049710 |                    0.000000 |                        0.000000 |                              0.001669 |                        nan        |
| DatlingerBock2017_TCR_CRISPR              | response_headroom  |         2 |              33 |        0.060606 |              0.071308 |                0.067010 |                    0.004299 |                        0.060282 |                             -0.001130 |                        nan        |
| PapalexiSatija2021_eccite_arrayed_RNA     | near_null          |         1 |               6 |        0.166667 |              0.051583 |                0.049425 |                    0.002159 |                        0.041848 |                             -0.000847 |                         -0.000847 |
| PapalexiSatija2021_eccite_arrayed_RNA     | null_dominated     |         4 |               6 |        0.666667 |              0.048190 |                0.048190 |                    0.000000 |                        0.000000 |                              0.005587 |                          0.005587 |
| PapalexiSatija2021_eccite_arrayed_RNA     | response_headroom  |         1 |               6 |        0.166667 |              0.055268 |                0.050918 |                    0.004350 |                        0.078716 |                             -0.004350 |                         -0.004350 |
| SchraivogelSteinmetz2020_TAP_SCREEN_chr11 | null_dominated     |         6 |               6 |        1.000000 |              0.313858 |                0.313858 |                    0.000000 |                        0.000000 |                              0.013240 |                        nan        |

## Headroom-Aware Decision Score

This evaluation-only score rewards relative RMSE improvement over no-change only in `response_headroom` units. In `null_dominated` and `near_null` units, it assigns no reward for tiny gains and penalizes models that are worse than no-change.

| model                 |   mean_headroom_aware_utility |   mean_response_gain |   mean_overreach_penalty |   mean_relative_delta_vs_null |   response_headroom_units |   evaluated_units |
|:----------------------|------------------------------:|---------------------:|-------------------------:|------------------------------:|--------------------------:|------------------:|
| additive              |                     -0.015796 |             0.019913 |                 0.035709 |                     -0.013459 |                         6 |                48 |
| context_mean          |                     -0.024161 |             0.020290 |                 0.044451 |                     -0.022131 |                         6 |                48 |
| context_residual      |                     -0.014298 |             0.019089 |                 0.033387 |                     -0.012719 |                         6 |                48 |
| global_mean           |                     -0.003092 |             0.018368 |                 0.021460 |                     -0.000038 |                         6 |                48 |
| low_rank              |                     -0.011663 |             0.019956 |                 0.031619 |                     -0.007736 |                         6 |                48 |
| no_change             |                      0.000000 |             0.000000 |                 0.000000 |                      0.000000 |                         6 |                48 |
| null_guarded_residual |                     -0.043506 |             0.008746 |                 0.052253 |                     -0.041683 |                         4 |                 9 |
| pathway_neighbor      |                     -0.003092 |             0.018368 |                 0.021460 |                     -0.000038 |                         6 |                48 |
| perturbation_mean     |                     -0.003092 |             0.018368 |                 0.021460 |                     -0.000038 |                         6 |                48 |
| ridge                 |                     -0.022917 |             0.020055 |                 0.042973 |                     -0.021126 |                         6 |                48 |

The report preserves failures and does not imply improvement over baselines.
