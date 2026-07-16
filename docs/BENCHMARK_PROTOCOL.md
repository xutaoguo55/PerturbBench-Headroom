# Benchmark Protocol

Confirmatory evaluation uses frozen group-level OOD splits. The supported protocols are leave-study, laboratory, donor, cell type, perturbation, perturbation family, combination, and joint new-context/new-perturbation. Laboratory-held-out evaluation requires informative laboratory metadata in at least two groups; constant or unreported values are audited as unsupported rather than silently treated as independent laboratories.

All feature fitting, baseline fitting, residual fitting, calibration, and abstention threshold selection use training and calibration partitions only. In `context-available`, held-out controls are exposed only for test-context construction; in `context-unavailable`, no held-out cells are exposed.

Headline summaries macro-average perturbation-context units. Test results must include RMSE, Pearson, Spearman, R2, direction accuracy, top-k DEG overlap, interval coverage/width, OOD score, and selective risk. Results from synthetic data are engineering validation, not biological evidence.

`python3 -m perturbshift_uq.cli split-audit --output-dir reports/split_audit` writes the synthetic protocol/context matrix used to audit split semantics. This is an engineering check for split availability and leakage guards, not a biological benchmark.

Headroom-aware reporting is required for benchmark expansion. Aggregated reports must include `null_dominance_results.csv`, `headroom_strata_summary.csv`, and `headroom_decision_summary.csv`. The response-headroom discovery and nontriviality gates are defined in `docs/RESPONSE_HEADROOM_DISCOVERY_PROTOCOL.md`.
