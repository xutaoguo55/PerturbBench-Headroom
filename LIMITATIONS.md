# Limitations

- Only synthetic data have been executed so far; no public-data generalization claim is supported.
- The current context representation is control pseudobulk PCA, not a cellular distribution encoder.
- Drug molecular features, gene-network priors, and pathway enrichment are unimplemented.
- The validated backend is CPU scikit-learn; GPU support is planned but absent.
- Three-seed analysis, bootstrap confidence intervals, ablations, and real-data failure analysis remain unrun.
