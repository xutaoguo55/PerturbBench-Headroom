# Limitations

- Only two bounded public-data smoke datasets have been executed so far. They support single-study leave-perturbation-out smoke and narrow two-dataset leave-study-out smoke over 78 shared genes under context-available and context-unavailable modes. They do not support leave-donor, leave-cell-type, laboratory, cross-platform, drug, combination-perturbation, or broad confirmatory external-generalization claims.
- The current context representation is control pseudobulk PCA, not a cellular distribution encoder.
- Drug molecular features and pathway enrichment are unimplemented. GRN priors are implemented only as optional audited edge-list soft smoothing and have been validated only on a synthetic fixture, not on a real external GRN source.
- The validated backend is CPU scikit-learn; GPU support is planned but absent.
- The current public-data smoke results are negative for the main residual model versus the no-change baseline on RMSE in both registered datasets. These results are retained and must not be hidden by later reports.
- The bounded leave-study-out smoke is also negative: the main residual model is worse than all simple baselines, 90% intervals under-cover, and validation-selected abstention retained zero test units. This is recorded as a failure, not a successful rejection mechanism.
- The context-unavailable leave-study-out smoke is negative as well: the main residual model is effectively tied with global/context mean, remains worse than no-change, under-covers at 90%, and validation-selected abstention retains all test units.
- Three-seed public-data aggregation, paired bootstrap comparisons, calibration summaries, selective-risk summaries, and failure-case tables have been run only for the small Schraivogel chromosome 11 and Datlinger/Bock smoke configurations. Larger independent datasets, hierarchical leave-study summaries beyond this two-dataset smoke, real GRN/no-GRN ablations, and distributional single-cell outcomes remain unrun.
