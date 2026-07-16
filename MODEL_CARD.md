# Model Card: ContextResidualModel

The model predicts a control-subtracted pseudobulk gene-expression delta as a strong simple baseline plus a low-rank interaction between a control-only context representation and perturbation identity.

It outputs an ensemble mean, ensemble standard deviation, and empirical residual standard deviation. Split conformal calibration is a separate validation-only step. Smoke commands also expose an optional null-guarded fallback to no-change, with its threshold learned from calibration units only. Optional GRN edge-list soft smoothing is implemented for audited synthetic engineering runs; GPU training remains unvalidated.

It must not be used for clinical decisions, unsupported perturbation claims, or environments where data provenance and split isolation cannot be established.
