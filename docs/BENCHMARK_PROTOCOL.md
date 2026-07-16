# Benchmark Protocol

Confirmatory evaluation uses frozen group-level OOD splits. The supported protocols are leave-study, donor, cell type, perturbation, perturbation family, combination, and joint new-context/new-perturbation.

All feature fitting, baseline fitting, residual fitting, calibration, and abstention threshold selection use training and calibration partitions only. In `context-available`, held-out controls are exposed only for test-context construction; in `context-unavailable`, no held-out cells are exposed.

Headline summaries macro-average perturbation-context units. Test results must include RMSE, Pearson, Spearman, R2, direction accuracy, top-k DEG overlap, interval coverage/width, OOD score, and selective risk. Results from synthetic data are engineering validation, not biological evidence.
