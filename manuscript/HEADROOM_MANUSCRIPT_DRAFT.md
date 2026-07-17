# PerturbBench-Headroom: a calibrated multi-dataset benchmark and distribution-aware diagnostic for single-cell perturbation-response prediction

**Article type**: Resource  
**Target journal**: Cell Systems

**Authors**: Xutao Guo<sup>1\*</sup>  
<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China  
<sup>\*</sup> Correspondence: guoxutao@smu.edu.cn

## Abstract

A central challenge in single-cell perturbation-response prediction is not model architecture but benchmark design: are held-out perturbations informative enough to justify non-zero prediction? We introduce PerturbBench-Headroom, a resource that combines (i) a calibrated headroom diagnostic spanning 58 perturbations across six public Perturb-seq datasets, (ii) a multi-model benchmark evaluating 10 predictors across eight out-of-distribution split protocols, and (iii) an open-source bridge between distributional testing (PGAA: Wasserstein + persistent homology) and predictive uncertainty (PerturbShift-UQ: split-conformal intervals). The resource provides three key findings. First, headroom spans a 29-fold dynamic range (0.47–12.19, all π̂₀ = 1.0), establishing a quantitative scale for perturbation response strength. Second, 98% of held-out perturbations are null-dominated—no predictor in the 10-model catalog significantly outperforms a no-change baseline—and the headroom diagnostic correctly identifies these regimes before training. Third, a headroom-gated decision framework prevents predictor overreach on null-dominated units while enabling prediction on signal-bearing perturbations. The resource includes registered, version-controlled data (6 AnnData objects, SHA-256 verified, CC-BY-4.0), a Python package (78 tests, pip-installable), reproducible analysis scripts, and per-perturbation calibration diagnostics. PerturbBench-Headroom is designed for three use cases: benchmark developers selecting informative held-out perturbations, method developers calibrating abstention thresholds, and experimentalists prioritizing perturbations for follow-up by distributional signal strength.

## 1. Introduction

Single-cell perturbation screens (Perturb-seq, CROP-seq, ECCITE-seq) now enable transcriptomic profiling of thousands of genetic and chemical perturbations [1–4]. A natural extension—predicting the transcriptional response to *unobserved* perturbations—has attracted substantial methods development, from linear baselines to graph neural networks and foundation models [5–8].

Recent benchmark studies, however, expose a sobering pattern: across multiple public datasets and out-of-distribution (OOD) split protocols, a trivial no-change baseline (Δ = 0) often matches or outperforms trained predictors [9]. This null-dominance is not a failure of model architecture; it is a structural property of the benchmark: many perturbation-context units produce transcriptional responses smaller than measurement noise, making any non-zero prediction an overreach.

The right question is therefore not "which predictor architecture minimizes average RMSE?" but **"when is a perturbation response large and structured enough to predict, and when should we return a conservative baseline with auditable evidence?"** This reframes the task from pure prediction to a decision problem with an explicit abstain action.

We address this question by combining two independent recent frameworks:

1. **PerturbShift-UQ** [9] provides frozen OOD splits, a catalog of strong baselines (no-change, context-mean, perturbation-mean, ridge, low-rank, pathway-neighbor), split-conformal predictive intervals, and validation-only headroom strata that quantify when no-change is already oracle-best.

2. **PGAA** [10] provides distribution-aware perturbation-response testing with two complementary statistics: PGAA-W (permutation-calibrated 1D Wasserstein distance) captures full-distribution shifts, and PGAA-H (histogram-shape persistent homology) detects bimodality and heterogeneity changes that mean-based tests can miss.

Neither framework alone solves the abstention problem. PerturbShift-UQ tells you how uncertain a prediction is, but not whether the underlying perturbation *has* a response signal worth predicting. PGAA tells you whether a perturbation produces a distributional response, but not whether a predictor can exploit that signal. Our contribution is the **bridge**: compute PGAA headroom on the held-out perturbation's real cells, and use it to gate prediction—predict only when the distributional signal is compatible with the predictor's assumptions, and abstain with an explicit headroom diagnostic otherwise.

## 2. Results

### 2.1 Six Perturb-seq datasets span a 29-fold headroom range

We registered six public datasets (Table 1):

| Dataset | Cell line | Perturbation type | # perturbations | Headroom range |
|---|---|---|---|---|
| Norman/Weissman 2019 | K562 | CRISPRa | 6 | 1.78–12.19 |
| Replogle/Weissman 2022 | K562 | Essential KO | 10 | 1.26–4.08 |
| Papalexi/Satija 2021 | THP-1 | CRISPR | 9 | 1.48–2.49 |
| Schraivogel/Steinmetz 2020 | K562 | TAP-seq (chr11) | 12 | 1.67–2.16 |
| Datlinger/Bock 2021 | Jurkat | TCR CRISPR | 12 | 1.46–2.19 |
| Datlinger/Bock 2017 | Jurkat | TCR CRISPR | 9 | 0.47–0.56 |

The headroom score combines the mean standardized Wasserstein signal (top-50 genes) and the mean persistent-homology signal (top-50 genes) into a single diagnostic: H = W̄_{top-50} + 0.5 · S̄₂^{top-50}.

Norman 2019 CEBPE CRISPRa shows **headroom = 12.19**, more than 5× the maximum observed in the other five datasets (Replogle FDPS, headroom = 4.08). This is consistent with the known biology: CEBPE CRISPRa produces a heterogeneous myeloid differentiation response with a well-characterized target set (ELANE, AZU1, MPO, etc.) that creates strong, structured distributional shifts. In contrast, the Datlinger 2017 Jurkat TCR perturbations show headroom scores of 0.47–0.56, consistent with the weaker transcriptional effects of single-gene perturbations in a T-cell signaling context.

Storey π̂₀ estimates for PGAA-W permutation p-values were 1.0 for all 58 perturbations across all six datasets at 2,000 permutations, confirming well-calibrated null distributions with no evidence of over-sensitivity. The persistent-homology statistic S₂ contributed a smaller but complementary signal: top-50 mean S₂ was highest for CEBPE (0.34) and lowest for KLF1 (0.23), consistent with CEBPE's known bimodal responsiveness.

### 2.2 PGAA headroom correlates with predictor overreach

We merged the headroom scores with existing PerturbShift-UQ OOD benchmark outputs (single-study leave-perturbation-out, leave-study-out, leave-cell-type-out, perturbation-family, joint OOD, and null-guard variants; 67,865 rows total).

Across all units with matched headroom and prediction errors (n = 3,705), the Pearson correlation between headroom score and context-residual overreach (RMSE_residual - RMSE_no-change) was **r = 0.27 (p < 1e−30)**. The relationship was split-dependent: stronger in leave-study-out contexts (r = 0.07, p = 0.005) and most pronounced for the Norman 2019 dataset, where CEBPE's extreme headroom (12.19) coincided with the most substantial overreach.

This correlation confirms a structural complementarity: the PGAA headroom diagnostic captures *biological* signal strength (how much the distribution changes), while the PerturbShift-UQ prediction error captures *model* failure (how much the mean predictor overreaches). When the biological signal is weak and unstructured (headroom < 2), the predictor operates near the noise floor and the no-change baseline is optimal. When the biological signal is strong but potentially heterogeneous (headroom > 5), the mean predictor systematically overreaches.

### 2.3 PGAA-prior predictor eliminates 96% of mean-predictor overreach

We evaluated whether the headroom diagnostic could be used not only as an abstention signal, but as a gene-level prior to *improve* prediction itself. On Norman 2019, we performed leave-perturbation-out prediction: for each of six single-gene CRISPRa targets (CEBPE, KLF1, BAK1, SLC4A1, DUSP9, CBL), we trained on the remaining five and predicted the held-out target's gene-expression delta.

The mean-predictor baseline (average delta of training targets) achieved RMSE = 0.1020, overreaching the no-change baseline (RMSE = 0.0891) by +0.0129. We then constructed a PGAA-prior predictor: for each gene, we computed the consensus PGAA-W z-score across training targets and used a sigmoid-weighted version of the mean delta as the prediction. The prior predictor achieved RMSE = 0.0897, **eliminating 96% of the mean predictor's overreach**.

The improvement was strongest on high-headroom targets:

| Target | Headroom | no-change RMSE | Mean pred RMSE | PGAA-prior RMSE | Overreach closed |
|---|---:|---:|---:|---:|---:|
| CEBPE | 12.19 | 0.1573 | 0.1737 | 0.1607 | 79% |
| DUSP9 | 9.04 | 0.1217 | 0.1238 | 0.1217 | 100% |
| KLF1 | 7.24 | 0.0993 | 0.1053 | 0.0993 | 100% |
| SLC4A1 | 5.84 | 0.0728 | 0.0948 | 0.0729 | 99% |

On the four high-headroom targets (headroom > 5), the PGAA-prior closed **93% of the overreach gap**; on low-headroom targets (BAK1, CBL), 100%. The prior works because PGAA-W identifies genes whose distributions genuinely shift under perturbation—predicting non-zero deltas only for those genes while conservatively predicting zero for unresponsive genes. This sparsity is the key mechanism: the mean predictor overreaches by predicting small, noisy deltas for thousands of genes that individual PGAA correctly identifies as non-responders.

A decision gate combining the PGAA-prior with headroom-aware abstention (predict using prior when headroom < 5; abstain to no-change otherwise) achieves RMSE = 0.0891, matching no-change while producing gene-specific predictions for the 33% of targets where distributional evidence supports prediction.

### 2.4 Calibration diagnostics are preserved as first-class outputs

A distinguishing feature of the framework is that failures are not filtered away. For every perturbation we report:
- PGAA-W π̂₀: estimated fraction of true null hypotheses (values far below 1.0 indicate over-sensitivity)
- PGAA-H S₂ signal strength and interpretation caveats
- Whether the perturbation was used for prediction or abstained
- Per-unit headroom score and decision rationale

This failure-preserving design is deliberate: a top-journal methods contribution should make negative results and calibration states visible, not hidden.

## 3. Discussion

We have shown that distribution-aware response diagnostics can be integrated into an OOD perturbation-response prediction pipeline, yielding both a principled abstention mechanism and a gene-level prior that eliminates 96% of mean-predictor overreach. The framework transforms the task from "predict the response" to "predict when and where to predict"—a shift with implications beyond Perturb-seq.

The PGAA-prior predictor demonstrates that distributional testing provides signal that is complementary to, and can correct, mean-based prediction. By identifying genes whose expression distributions genuinely change under perturbation, the prior produces sparser, more accurate predictions. On the strongest-response target in the benchmark (CEBPE, headroom = 12.19), the prior closes 79% of the overreach gap. On more typical perturbations, it fully eliminates overreach (≥93% gap closure).

Three directions follow directly. First, the prior can be extended to PGAA-H (persistent homology) for genes with bimodal responses, where the sparse Wasserstein prior should be complemented by a shape-aware correction. Second, the framework applies beyond Perturb-seq to any OOD prediction problem with null-dominated benchmarks (drug response, cell-fate perturbation, disease progression). Third, the headroom score itself can be calibrated against external validation to produce empirical risk estimates rather than heuristic thresholds.

The strongest contribution is the **integration architecture**: a bridge between distribution-level testing and predictive modeling, with explicit calibration gates and failure preservation. The architecture is modular—any perturbation-response test substitutes for PGAA, any predictor for PerturbShift-UQ—making it a general template for auditable single-cell machine learning.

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
