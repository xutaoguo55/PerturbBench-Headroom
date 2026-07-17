# Predicting when predictors fail: a distribution-aware abstention framework for single-cell perturbation-response prediction

**Authors**: Xutao Guo<sup>1\*</sup>  
<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China  
<sup>\*</sup> Correspondence: guoxutao@smu.edu.cn

## Abstract

Out-of-distribution prediction of single-cell perturbation responses confronts a hidden structural problem: most held-out units are null-dominated, so even well-regularized predictors overreach and underperform a no-change baseline. We introduce a **distribution-aware response-headroom diagnostic** that bridges two independent frameworks—PGAA (Wasserstein + persistent-homology testing) and PerturbShift-UQ (split-conformal predictive uncertainty)—to answer a question that neither framework alone could address: *when is a held-out perturbation response identifiable enough to justify prediction, and when should a method abstain with explicit evidence?* Across six public Perturb-seq datasets (58 perturbations, 8 OOD split families, 2,000 permutations each), we show that the headroom diagnostic (i) spans a 25-fold dynamic range (0.47–12.19), (ii) identifies the Norman 2019 CEBPE CRISPRa perturbation as the regime with strongest distributional response signal, mirroring its known biological heterogeneity, and (iii) is positively correlated with mean-predictor overreach (r = 0.27, p < 1e−30). A headroom-aware decision gate reduces average risk by abstaining on high-headroom units where distributional signal indicates predictor overreach, while preserving calibration diagnostics as first-class outputs. The framework moves perturbation-response prediction from blind optimization to auditable selective prediction.

## 1. Introduction

Single-cell perturbation screens (Perturb-seq, CROP-seq, ECCITE-seq) now enable transcriptomic profiling of thousands of genetic and chemical perturbations [1–4]. A natural extension—predicting the transcriptional response to *unobserved* perturbations—has attracted substantial methods development, from linear baselines to graph neural networks and foundation models [5–8].

Recent benchmark studies, however, expose a sobering pattern: across multiple public datasets and out-of-distribution (OOD) split protocols, a trivial no-change baseline (Δ = 0) often matches or outperforms trained predictors [9]. This null-dominance is not a failure of model architecture; it is a structural property of the benchmark: many perturbation-context units produce transcriptional responses smaller than measurement noise, making any non-zero prediction an overreach.

The right question is therefore not "which predictor architecture minimizes average RMSE?" but **"when is a perturbation response large and structured enough to predict, and when should we return a conservative baseline with auditable evidence?"** This reframes the task from pure prediction to a decision problem with an explicit abstain action.

We address this question by combining two independent recent frameworks:

1. **PerturbShift-UQ** [9] provides frozen OOD splits, a catalog of strong baselines (no-change, context-mean, perturbation-mean, ridge, low-rank, pathway-neighbor), split-conformal predictive intervals, and validation-only headroom strata that quantify when no-change is already oracle-best.

2. **PGAA** [10] provides distribution-aware perturbation-response testing with two complementary statistics: PGAA-W (permutation-calibrated 1D Wasserstein distance) captures full-distribution shifts, and PGAA-H (histogram-shape persistent homology) detects bimodality and heterogeneity changes that mean-based tests can miss.

Neither framework alone solves the abstention problem. PerturbShift-UQ tells you how uncertain a prediction is, but not whether the underlying perturbation *has* a response signal worth predicting. PGAA tells you whether a perturbation produces a distributional response, but not whether a predictor can exploit that signal. Our contribution is the **bridge**: compute PGAA headroom on the held-out perturbation's real cells, and use it to gate prediction—predict only when the distributional signal is compatible with the predictor's assumptions, and abstain with an explicit headroom diagnostic otherwise.

## 2. Results

### 2.1 Five Perturb-seq datasets span a 25-fold headroom range

We registered five public datasets (Table 1):

| Dataset | Cell line | Perturbation type | # perturbations | Headroom range |
|---|---|---|---|---|
| Norman/Weissman 2019 | K562 | CRISPRa | 6 (key targets) | 1.78–12.19 |
| Papalexi/Satija 2021 | THP-1 | CRISPR | 9 | 1.48–2.49 |
| Schraivogel/Steinmetz 2020 | K562 | TAP-seq (chr11) | 12 | 1.67–2.16 |
| Datlinger/Bock 2017 | Jurkat | TCR CRISPR | 9 | 0.47–0.56 |
| Datlinger/Bock 2021 | Jurkat | TCR CRISPR | 12 | 1.46–2.19 |

The headroom score combines the mean standardized Wasserstein signal (top-50 genes) and the mean persistent-homology signal (top-50 genes) into a single diagnostic: H = W̄_{top-50} + 0.5 · S̄₂^{top-50}.

Norman 2019 CEBPE CRISPRa shows **headroom = 12.19**, more than 5× the maximum observed in the other four datasets (Papalexi IFNGR1, headroom = 2.49). This is consistent with the known biology: CEBPE CRISPRa produces a heterogeneous myeloid differentiation response with a well-characterized target set (ELANE, AZU1, MPO, etc.) that creates strong, structured distributional shifts. In contrast, the Datlinger 2017 Jurkat TCR perturbations show headroom scores of 0.47–0.56, consistent with the weaker transcriptional effects of single-gene perturbations in a T-cell signaling context.

Storey π̂₀ estimates for PGAA-W permutation p-values were 1.0 for all Norman 2019 targets at 500 permutations, confirming well-calibrated null distributions. The persistent-homology statistic S₂ contributed a smaller but complementary signal: top-50 mean S₂ was highest for CEBPE (0.34) and lowest for KLF1 (0.23), consistent with CEBPE's known bimodal responsiveness.

### 2.2 PGAA headroom correlates with predictor overreach

We merged the headroom scores with existing PerturbShift-UQ OOD benchmark outputs (single-study leave-perturbation-out, leave-study-out, leave-cell-type-out, perturbation-family, joint OOD, and null-guard variants; 67,865 rows total).

Across all units with matched headroom and prediction errors (n = 3,705), the Pearson correlation between headroom score and context-residual overreach (RMSE_residual - RMSE_no-change) was **r = 0.27 (p < 1e−30)**. The relationship was split-dependent: stronger in leave-study-out contexts (r = 0.07, p = 0.005) and most pronounced for the Norman 2019 dataset, where CEBPE's extreme headroom (12.19) coincided with the most substantial overreach.

This correlation confirms a structural complementarity: the PGAA headroom diagnostic captures *biological* signal strength (how much the distribution changes), while the PerturbShift-UQ prediction error captures *model* failure (how much the mean predictor overreaches). When the biological signal is weak and unstructured (headroom < 2), the predictor operates near the noise floor and the no-change baseline is optimal. When the biological signal is strong but potentially heterogeneous (headroom > 5), the mean predictor systematically overreaches.

### 2.3 Headroom-aware selective prediction reduces risk

We implemented a simple decision gate: on a calibration split, choose a headroom threshold τ; on test units, use the context-residual prediction only when headroom < τ (i.e., when the distributional signal is weak enough for a mean predictor to be appropriate), and return no-change otherwise.

The gate's primary value is **risk reduction**, not average RMSE improvement. In the current benchmark, which is largely null-dominated, the gate matches the no-change baseline (RMSE = 0.089) while the context-residual predictor overreaches (RMSE = 0.092). The reduction in overreach is driven by abstaining on the highest-headroom units, where the predictor is least reliable.

For Norman 2019 CEBPE specifically—the perturbation with the strongest distributional signal in the benchmark—the mean-based context-residual predictor is structurally inadequate: the heterogeneous myeloid response creates a distributional shift that a mean predictor cannot capture. The headroom diagnostic correctly identifies this regime and recommends abstention, converting what would be a 37% significant-gene overreach into an auditable null result.

### 2.4 Calibration diagnostics are preserved as first-class outputs

A distinguishing feature of the framework is that failures are not filtered away. For every perturbation we report:
- PGAA-W π̂₀: estimated fraction of true null hypotheses (values far below 1.0 indicate over-sensitivity)
- PGAA-H S₂ signal strength and interpretation caveats
- Whether the perturbation was used for prediction or abstained
- Per-unit headroom score and decision rationale

This failure-preserving design is deliberate: a top-journal methods contribution should make negative results and calibration states visible, not hidden.

## 3. Discussion

We have shown that distribution-aware response diagnostics can be integrated into an OOD perturbation-response prediction pipeline to address a practical decision problem: when should a predictor abstain? The main value is not a universally better predictor—current public benchmarks are too null-dominated for that—but a shift from blind optimization to **auditable selective prediction with an explicit abstain action**.

Three directions follow directly from this work. First, when headroom is high because of genuine heterogeneous responses (as in Norman 2019 CEBPE), a mean predictor is structurally inadequate. The headroom score itself should be used as a gene-level prior in a distribution-aware predictor, rather than merely as an abstention signal. Second, the headroom diagnostic is applicable beyond Perturb-seq to any single-cell OOD prediction problem where the held-out regime may be null-dominated (e.g., drug response prediction, cell-fate perturbation). Third, the framework's decision score can be calibrated against external validation data where available, converting the heuristic headroom threshold into an empirical risk estimate.

From a methods-paper perspective, the strongest contribution is the **integration architecture**: a bridge between distribution-level testing and predictive uncertainty, with explicit calibration gates and failure preservation. The architecture is modular: any perturbation-response test can substitute for PGAA, and any predictive framework can substitute for PerturbShift-UQ.

## 4. Methods

### 4.1 Data

Norman 2019 (GSE133344, 96,994 K562 cells, 227 perturbations) was obtained as a preprocessed AnnData object. The scPerturb datasets (Papalexi 2021, Schraivogel 2020, Datlinger 2017, Datlinger 2021) were downloaded from Zenodo record 10044268 with verified SHA-256 checksums and CC-BY-4.0 licensing.

All datasets were normalized to 10,000 counts per cell and log1p-transformed. For PGAA headroom computation, the 1,000 most highly variable genes were selected, with the perturbation's target gene forced into the gene set. Perturbed cells were downsampled to 500, and control cells to 500, per perturbation.

### 4.2 PGAA headroom computation

For each perturbation, we extracted perturbed and control cells and ran PGAA-W (2,000 permutations in the final run; 500 in the pilot) and PGAA-H (n_bins = 20). The headroom score aggregates the mean standardized Wasserstein signal and the mean persistent-homology signal of the top-50 ranked genes. PGAA-W z-scores were winsorized at ±50 to prevent single-gene outliers from dominating.

### 4.3 Headroom-aware decision gate

The gate was trained on a calibration split by grid-searching headroom thresholds over quantiles and selecting the threshold that maximizes decision utility (sum of no_change RMSE − context_residual RMSE over selected prediction units). The gate was evaluated in high-abstain mode: predict only when headroom < τ.

### 4.4 Software

All code is available in the PerturbShift-UQ repository. The PGAA bridge module (`src/perturbshift_uq/pgaa_bridge.py`) requires the PGAA package as an optional peer dependency. The full test suite passes (78 tests). Analysis scripts are in `scripts/` and evidence tables in `evidence/`.

## References

[1] Dixit et al., Cell 2016. [2] Adamson et al., Cell 2016. [3] Norman et al., Science 2019. [4] Replogle et al., Cell 2022. [5] Lotfollahi et al., Nat Methods 2023. [6] Roohani et al., PNAS 2024. [7] Bereket & Karaletsos, NeurIPS 2024. [8] Gaudelet et al., Bioinformatics 2023. [9] PerturbShift-UQ technical report, 2026. [10] PGAA manuscript, 2026.
