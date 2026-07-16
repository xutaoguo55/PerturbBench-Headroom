# Limitations

- Only one bounded public-data smoke dataset has been executed so far. It is a single-study K562 CRISPR screen slice and does not support leave-study, leave-donor, leave-cell-type, laboratory, cross-platform, drug, or combination-perturbation generalization claims.
- The current context representation is control pseudobulk PCA, not a cellular distribution encoder.
- Drug molecular features, gene-network priors, and pathway enrichment are unimplemented.
- The validated backend is CPU scikit-learn; GPU support is planned but absent.
- The current public-data smoke result is negative for the main residual model versus the no-change baseline on RMSE. This result is retained and must not be hidden by later reports.
- Three-seed public-data aggregation, paired bootstrap comparisons, calibration summaries, selective-risk summaries, and failure-case tables have been run only for the small Schraivogel chromosome 11 smoke configuration. Larger independent datasets, hierarchical multi-study summaries, GRN ablations, and distributional single-cell outcomes remain unrun.
