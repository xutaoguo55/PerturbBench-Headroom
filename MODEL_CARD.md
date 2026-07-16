# Model Card: ContextResidualModel

The model predicts a control-subtracted pseudobulk gene-expression delta as a strong simple baseline plus a low-rank interaction between a control-only context representation and perturbation identity. The detailed model card is maintained at `docs/MODEL_CARD.md`.

It outputs an ensemble mean, ensemble standard deviation, and empirical residual standard deviation. Split conformal calibration is a separate validation-only step. Smoke commands also expose an optional null-guarded fallback to no-change, with its threshold learned from calibration units only. Optional GRN edge-list soft smoothing is implemented for audited synthetic engineering runs; GPU training remains unvalidated.

Bounded CPU smoke runs have been executed on four checksum-verified public AnnData files, including exploratory leave-study, leave-cell-type, and one-unit drug-combination configurations. These are not confirmatory external-generalization results; the main residual model did not consistently beat no-change, and no mechanistic GRN claim is made. It must not be used for clinical decisions, unsupported perturbation claims, or environments where data provenance and split isolation cannot be established.
