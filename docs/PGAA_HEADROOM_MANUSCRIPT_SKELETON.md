# Manuscript Skeleton: Distribution-aware headroom for out-of-distribution perturbation-response prediction

## Target venues
- Primary: **Cell Systems** or **Nature Computational Science**
- Fallback: **Cell Reports Methods**, **Bioinformatics**, **BMC Bioinformatics**

## One-sentence thesis

Perturbation-response predictors fail because most held-out perturbation-context units are null-dominated; adding a distribution-aware response-headroom diagnosis from PGAA lets a decision framework abstain when prediction headroom is absent and predict only when a real distributional signal exists.

## Central method object

A **headroom-aware perturbation-response decision framework** that combines:
1. **PerturbShift-UQ**: out-of-distribution pseudo-bulk delta prediction with split-conformal uncertainty and validation-only abstention.
2. **PGAA bridge**: distribution-aware response detection (Wasserstein + persistent-homology) computed on the held-out unit's real cells.
3. **Decision gate**: return a prediction only when PGAA detects sufficient distributional response headroom; otherwise return no-change with an auditable diagnostic.

## Results skeleton

### Result 1: Current OOD benchmarks are largely null-dominated
- Reproduce PerturbShift-UQ findings across registered datasets.
- Show no-change is oracle-best or near-oracle-best for most units.
- Define response-headroom strata and show they are sparse in current data.

### Result 2: PGAA detects real distributional response headroom
- For each perturbation-context unit, compute PGAA-W and PGAA-H.
- Show that PGAA headroom correlates with oracle response magnitude.
- Calibration diagnostics (pi0-hat) flag units where shape-based inference is unreliable.

### Result 3: Headroom-aware selective prediction improves decision utility
- Baseline: always predict (context_residual), always no-change, split-conformal abstention only.
- Proposed: PGAA-gated prediction.
- Decision score rewards correct predictions in response-headroom units and penalizes overreach in null-dominated units.
- Show utility improvement across datasets/splits.

### Result 4: Failure modes are preserved and auditable
- Units where PGAA headroom is high but predictor fails.
- Units where PGAA calibration is poor (S2 over-sensitive).
- Negative results are reported, not filtered.

### Result 5: Expanded benchmark confirms generalization
- Norman 2019, Adamson 2016, Replogle 2022, Papalexi, Schraivogel, Datlinger, SciPlex3.
- Leave-study, leave-cell-type, leave-perturbation-family, drug-combination splits.
- Decision utility improvement is consistent where response headroom exists.

## Figure plan

### Figure 1: Concept
- Pipeline: perturbation-context unit -> PGAA headroom diagnosis -> predict or abstain.
- Contrast with current predict-then-abstain pipeline.

### Figure 2: Null dominance in current OOD benchmarks
- Bar plot: fraction of null-dominated / near-null / response-headroom units per dataset/split.
- Current methods have negative decision utility because they overpredict.

### Figure 3: PGAA headroom correlates with real response
- Scatter: PGAA headroom score vs oracle response magnitude (e.g., no-change RMSE).
- Show S1 and S2 contribute complementary information.

### Figure 4: Headroom-aware decision improves utility
- Bar plot: decision utility for no-change, context_residual, conformal abstention, PGAA-gated.
- Per-dataset and overall macro summaries.

### Figure 5: Calibration and failure preservation
- PGAA pi0-hat per perturbation; flag over-sensitive cases.
- Examples of high-headroom successes and low-headroom failures.

### Extended Data
- Full benchmark results table.
- Dataset manifests and provenance.
- Sensitivity to n_perms, n_bins, top_k.

## Methods highlights

### PGAA headroom computation
- For each perturbation-context unit, aggregate perturbed cells and matched controls.
- Run PGAA-W (Wasserstein z-score, 2000 permutations) and PGAA-H (histogram-shape, n_bins=20).
- Aggregate to unit-level headroom_score = top_k_mean_z_score + 0.5 * top_k_mean_S2.
- Report calibration diagnostics (pi0-hat) and flag over-sensitive perturbations.

### Headroom-aware decision gate
- Calibration set: compute PGAA headroom and residual model RMSE.
- Learn a threshold (or fixed rule) that selects units with headroom_score > tau.
- Test set: if selected, use context_residual prediction; otherwise use no-change.
- Threshold is chosen on calibration units only.

### Decision score
- Reward: relative RMSE improvement over no-change in response-headroom units.
- Penalty: relative RMSE loss over no-change in null-dominated / near-null units.
- Report coverage (fraction of units where prediction is used) and selective risk.

## Claim boundaries

| Evidence level | Allowed claim |
|---|---|
| Synthetic + one real dataset pilot | Proof of concept |
| Multiple registered real datasets with response-headroom units | Headroom-aware selective prediction improves decision utility |
| Cross-split consistency (study/cell-type/family/drug) | Preliminary generalization |
| New wet-lab validation | True predictive validation |

## Required next artifacts

1. `evidence/pgaa_headroom_papalexi.tsv` (batch script running)
2. `evidence/pgaa_headroom_schraivogel.tsv`
3. `evidence/pgaa_headroom_datlinger2017.tsv`
4. `evidence/pgaa_headroom_datlinger2021.tsv`
5. `evidence/pgaa_headroom_sciplex3.tsv`
6. `evidence/pgaa_headroom_norman2019.tsv` (requires new dataset registration)
7. `evidence/pgaa_headroom_replogle2022.tsv` (requires new dataset registration)
8. `scripts/headroom_gated_decision.py`: merge headroom with benchmark results and compute decision utility.
9. `docs/HEADROOM_DECISION_RESULTS.md`: report.
10. `manuscript/HEADROOM_MANUSCRIPT.md`: final paper.

## Immediate next steps

1. Finish batch PGAA headroom for Papalexi.
2. Compute headroom for Schraivogel, Datlinger 2017/2021, SciPlex3.
3. Merge headroom with existing benchmark_results.csv files.
4. Implement headroom-gated decision script and compute decision utility.
5. If utility improves, register Norman 2019 and Replogle 2022 to strengthen benchmark.
6. Draft manuscript around the skeleton above.
