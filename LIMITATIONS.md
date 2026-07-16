# Limitations

- Only two bounded public-data smoke datasets have been executed so far. They are single-study cell-line CRISPR screen slices and do not support leave-study, leave-donor, leave-cell-type, laboratory, cross-platform, drug, or combination-perturbation generalization claims.
- The current context representation is control pseudobulk PCA, not a cellular distribution encoder.
- Drug molecular features, gene-network priors, and pathway enrichment are unimplemented.
- The validated backend is CPU scikit-learn; GPU support is planned but absent.
- The current public-data smoke results are negative for the main residual model versus the no-change baseline on RMSE in both registered datasets. These results are retained and must not be hidden by later reports.
- Three-seed public-data aggregation, paired bootstrap comparisons, calibration summaries, selective-risk summaries, and failure-case tables have been run only for the small Schraivogel chromosome 11 and Datlinger/Bock smoke configurations. Larger independent datasets, hierarchical leave-study summaries, GRN ablations, and distributional single-cell outcomes remain unrun.
