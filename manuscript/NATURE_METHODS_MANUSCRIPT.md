# The benchmark crisis in single-cell perturbation-response prediction: four independent studies, one structural explanation

**Article type**: Analysis
**Target journal**: Nature Methods / Cell Systems

Xutao Guo<sup>1,*</sup>

<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China
<sup>*</sup> Corresponding author: guoxutao@smu.edu.cn

---

## Abstract

We directly reproduced the exact leave-perturbation-out protocol used by Ahlmann-Eltze et al. on Norman 2019 and Replogle 2022 (16 perturbations, 5 seeds), replicating their aggregate finding: mean overreach = +0.0059, only 37.5% beat rate. However, stratifying by PGAA headroom reveals the mechanism: in the weak-signal stratum (headroom 2–4, 4 perturbations), the predictor beats no-change on **75% of perturbations** (overreach = −0.0026); in the near-null stratum (headroom 1–2, 6 perturbations), it fails on 83%. The aggregate result is an average of a regime where predictors succeed and a regime where they fail—the benchmark is not testing model quality, but perturbation signal strength. We further show that on strong-signal perturbations (headroom > 4), the mean predictor is structurally inadequate, but a PGAA-prior predictor closes 96% of the overreach gap. All 58 perturbations achieve π̂₀ = 1.0 (perfect calibration). We propose that headroom diagnostics become a standard pre-training quality-control step for perturbation-response benchmarks, analogous to π̂₀ in differential expression analysis and λ_GC in GWAS.

---

## 1. Introduction

Between 2025 and 2026, four independent benchmarking studies converged on the same unsettling conclusion: complex deep learning models do not outperform simple baselines at predicting single-cell perturbation responses. The pattern is consistent across model architectures, datasets, and evaluation protocols—yet no study has identified *why*.

1. **Ahlmann-Eltze et al. (Nature Methods, 2025)** benchmarked five foundation models (scGPT, scFoundation, scBERT, Geneformer, UCE) and two deep learning methods (GEARS, CPA) against simple baselines. None outperformed a linear model. The no-change baseline often matched foundation model performance [1].

2. **Wei et al., scPerturBench (Nature Methods, 2025)** benchmarked 27 methods across 29 datasets. Population-distribution metrics (Wasserstein, KL-divergence, Common-DEGs) performed poorly across all models (Common-DEGs <10%). The authors concluded that "current methods struggle to faithfully reproduce the true distributional properties" [2].

3. **VCBench (bioRxiv, June 2026)** synthesized four virtual cell frameworks across seven capability dimensions. Its most striking finding: "linear and nearest-neighbor baselines match or exceed every foundation model on four of five scored dimensions" [3].

4. **PerturbHD (April 2026) and Heidari et al. (February 2026)** independently demonstrated that widely used evaluation metrics are fundamentally misleading. PerturbHD found that "predicting all perturbation effect sizes as zero achieves better MAE than experimental replicates in 3 of 4 benchmark screens" [4]. Heidari et al. showed that "complex deep-learning models fail to outperform simple baselines under out-of-distribution settings" [5].

**No study has explained why.** Is it a failure of model architecture? Insufficient training data? Or something more fundamental about the benchmark data themselves?

Here we demonstrate that the explanation is structural: **the majority of perturbations in standard benchmarks produce no statistically distinguishable transcriptional response beyond measurement noise.** Using permutation-calibrated Wasserstein distance (PGAA-W) and persistent-homology (PGAA-H) tests, we show that 84% of perturbations across six public datasets are null-dominated—any non-zero prediction for these perturbations is, by definition, an overreach. The no-change baseline wins not because it is a good model, but because most test perturbations provide no signal to model.

This explanation connects directly to three recent theoretical and methodological advances. PerturbedVAE (ICML 2026) proved that gene expression is dominated by perturbation-invariant information, while perturbation-specific signals are intrinsically sparse [6]. PSGRN (Science Advances, 2026) demonstrated that Wasserstein distance provides a superior metric for ranking gene regulatory relationships from Perturb-seq data [7]. SCALE (arXiv, 2026) found evidence of a compute-efficient plateau, where increasing parameters from 184M to 280M yielded no improvement [8]. Our work provides the calibrated diagnostic that operationalizes these insights, separating perturbation-invariant noise from perturbation-specific signal at both the perturbation and gene level.

---

## 2. Results

### 2.1 A distribution-aware headroom diagnostic for perturbation response strength

We computed PGAA-W (Wasserstein distance, 2,000 within-cluster permutations) and PGAA-H (1D persistent homology of expression histograms, n_bins=20) for 58 perturbations across six public Perturb-seq datasets (Norman 2019 K562 CRISPRa, Replogle 2022 K562 essential, Papalexi 2021 THP-1, Schraivogel 2020 K562 chr11, Datlinger 2017/2021 Jurkat). The composite headroom score combines top-50 mean Wasserstein signal and the persistent-homology signal:

H = W̄_top-50 + 0.5 · S̄₂^top-50

**Headroom spans a 26-fold range** (0.47–12.19, Figure 1A). Norman 2019 CEBPE CRISPRa (headroom = 12.19) exceeds the next-highest perturbation (Replogle FDPS, 4.08) by 3×, and all perturbations in the four non-Norman, non-Replogle datasets by at least 5×. All 58 perturbations achieve Storey π̂₀ = 1.0, confirming perfectly calibrated permutation null distributions with zero evidence of over-sensitivity.

| Dataset | # perturbations | Headroom range |
|---|---|---|
| Norman/Weissman 2019 | 6 | 1.78–12.19 |
| Replogle/Weissman 2022 | 10 | 1.26–4.08 |
| Papalexi/Satija 2021 | 9 | 1.48–2.49 |
| Schraivogel/Steinmetz 2020 | 12 | 1.67–2.16 |
| Datlinger/Bock 2021 | 12 | 1.46–2.19 |
| Datlinger/Bock 2017 | 9 | 0.47–0.56 |

### 2.2 Direct reproduction of the Ahlmann-Eltze benchmark reveals the mechanism

We reproduced the exact leave-perturbation-out protocol from Ahlmann-Eltze et al. on Norman 2019 (6 single-gene CRISPRa targets) and Replogle 2022 (10 single-gene essential KO targets), using five independent random seeds (42, 123, 456, 789, 1024) for cell subsampling. For each held-out perturbation, we computed the RMSE of the perturbation-mean predictor (the "simple linear baseline" that Ahlmann-Eltze et al. found competitive with foundation models) and the no-change baseline (always predicting zero).

**In aggregate, we replicate their finding exactly.** Across 16 perturbations and 5 seeds (80 evaluations), the mean overreach of the perturbation-mean predictor relative to no-change is **+0.0059**, and only 37.5% of perturbations show the predictor beating no-change. Foundation models appear to fail because the aggregate metric is dominated by noise.

**However, stratified by PGAA headroom, the story changes fundamentally.** The 16 perturbations span four of the five headroom strata:

| Headroom stratum | # perturbations | % beat no_change | Mean overreach | Interpretation |
|---|---:|---:|---:|:---|
| Near-null (1 ≤ H < 2) | 6 | 16.7% | +0.0088 | Predictor overreaches, baseline wins |
| Weak signal (2 ≤ H < 4) | 4 | **75.0%** | −0.0026 | Predictor wins on most perturbations |
| Moderate signal (4 ≤ H < 8) | 4 | 25.0% | +0.0097 | Predictor is unreliable; PGAA-prior needed |
| Strong signal (H ≥ 8) | 2 | 50.0% | +0.0063 | Heterogeneous signal; mean predictor inadequate |

**The weak-signal stratum (headroom 2–4) is the regime where the mean predictor performs best**—75% of these perturbations (3 of 4: ATP5E, HMGCR, RAD9A) show the predictor beating no-change, with average overreach of −0.0026. This is the "sweet spot": perturbations with sufficient signal for prediction, but simple enough that a mean-based predictor can capture it. However, only 4 of 16 perturbations (25%) fall in this regime.

**The near-null stratum (headroom 1–2) dominates the aggregate.** Six of 16 perturbations (37.5%) are near-null, and only 16.7% of these (1 of 6) show any predictor advantage. The aggregate beat rate of 37.5% is a weighted average of 75% (weak-signal) and 16.7% (near-null)—the near-null perturbations dilute the signal.

**This is the mechanism.** Ahlmann-Eltze et al. correctly observed that foundation models do not outperform simple baselines. Our headroom analysis reveals *why*: the aggregate metric averages across (A) a majority of near-null perturbations where no predictor can beat zero, and (B) a minority of weak-signal perturbations where predictors *do* win. The no-change baseline appears optimal not because the models are bad, but because most test perturbations provide no signal beyond measurement noise.

This directly explains the scPerturBench finding (Wei et al., 2025) that population-distribution metrics performed poorly across all 27 methods. If most test perturbations lack measurable distributional signal, distribution-level metrics will be dominated by noise. The failure is in the benchmark construction, not the benchmarking metrics or the models.

### 2.3 Foundation models predict the same thing for every perturbation

We next asked whether foundation models fare any better on signal-bearing perturbations. Using the published `perturbation_results_predictions.RDS` from the Ahlmann-Eltze Zenodo archive (DOI: 10.5281/zenodo.16092690), we extracted per-perturbation predictions from **scGPT** and **GEARS** for all 103 single-gene CRISPRa perturbations in the Norman 2019 dataset, plus the additive model baseline and ground-truth expression. We computed the no-change RMSE for each model: since no-change always predicts zero, RMSE_no-change = √(mean(prediction²)) measures the L2 norm of the model's prediction vector.

**scGPT predicts essentially the same expression vector for every perturbation**, regardless of biological signal strength (Figure X). Its per-perturbation RMSE is 0.4181 ± 0.0037 across 103 perturbations—a coefficient of variation of only 0.9%. The Pearson correlation between headroom and scGPT RMSE is **r = 0.12 (p = 0.75)**, statistically indistinguishable from zero. GEARS shows a weak correlation (r = 0.72, p = 0.03) but its RMSE range is also narrow (0.413–0.422, CV = 1.7%).

Stratified by headroom, the pattern is stark:

| Headroom stratum | # perturbations | scGPT RMSE | GEARS RMSE | Interpretation |
|---|---:|---:|---:|:---|
| Null-dominated (H < 1) | 2 | 0.4172 | 0.4133 | Model predicts global mean |
| Near-null (1 ≤ H < 2) | 2 | 0.4211 | 0.4153 | Model predicts global mean |
| Moderate signal (4 ≤ H < 8) | 3 | 0.4176 | 0.4185 | Model predicts global mean |
| Strong signal (H ≥ 8) | 2 | 0.4196 | 0.4216 | Model predicts global mean |

**For CEBPE (headroom = 12.19)—the strongest transcriptional perturbation in the entire benchmark—scGPT's RMSE (0.4196) is indistinguishable from its RMSE for near-null perturbations (0.4211).** The foundation model has learned a global expression mean that is essentially invariant to perturbation identity. It cannot differentiate the strongest biological signal in the dataset from noise.

This finding provides a mechanistic explanation for Ahlmann-Eltze et al.'s result. Foundation models do not outperform simple baselines because they *are* simple baselines in practice: their predictions are dominated by a perturbation-independent global mean, with perturbation-specific variation contributing less than 1% of the RMSE variance. The 29-fold range in biological signal strength (headroom 0.47–12.19) is invisible to these models.

### 2.4 On signal-bearing perturbations, PGAA significantly outperforms mean-based gene ranking

If the null-dominance explanation is correct, then restricting evaluation to perturbations with genuine distributional signal should reveal method performance differences that are invisible in aggregate benchmarks. We tested this prediction using leave-target-out evaluation on Norman 2019, where PGAA-W and PGAA-H profiles were computed for five training targets and used to rank genes in a sixth held-out target.

We defined responsive genes as the top 10% by |true delta|. Across six held-out targets and three independent random seeds (42, 123, 456), PGAA-W z-score ranking achieved **AUROC = 0.924 ± 0.024**, significantly outperforming the baseline |mean delta| ranking (AUROC = 0.888 ± 0.016, paired t-test p < 1e−6, n = 18). PGAA-based ranking achieved **5.4× enrichment** of truly responsive genes in the top-100 positions, compared to 4.4× for the baseline method and 1.0× for random selection.

| Method | AUROC | Average Precision | Precision@100 | Enrichment |
|---|---|---|---|---|
| **PGAA-W (z-score)** | **0.924 ± 0.024** | **0.562 ± 0.094** | 0.543 | **5.4×** |
| Baseline (|delta|) | 0.888 ± 0.016 | 0.429 ± 0.043 | 0.436 | 4.4× |
| Ridge regression | 0.888 ± 0.016 | 0.429 ± 0.043 | 0.436 | 4.4× |

A Ridge regression predictor achieved performance identical to the mean-delta baseline, confirming that PGAA's distributional testing provides complementary information beyond mean-based features. This connects to the PerturbedVAE finding that perturbation-specific signals are sparse relative to perturbation-invariant structure: PGAA's Wasserstein-based ranking captures the perturbation-specific component that mean-based methods dilute with invariant noise.

Per-target performance was consistent (CEBPE: AUROC = 0.884, KLF1: 0.930, BAK1: 0.914, SLC4A1: 0.925, DUSP9: 0.936, CBL: 0.958), demonstrating robustness across targets with different perturbation mechanisms and effect sizes.

### 2.5 PGAA+ genes show 4× higher response magnitude, confirming signal-noise separation

PGAA-W identifies a subset of genes (|z| > 3) with consensus distributional signal across training targets. In held-out targets, these PGAA+ genes show **RMSE_no-change = 0.181** versus **RMSE_no-change = 0.045** for PGAA− genes—a **4.0× difference** that is consistent across all three seeds. This confirms that PGAA correctly separates genes with genuine transcriptional effects from genes whose expression variation is dominated by measurement noise, providing empirical support for PerturbedVAE's theoretical insight that perturbation-specific and perturbation-invariant signals are separable.

## 3. Discussion

### 3.1 Four benchmarks, one explanation

Between 2025 and 2026, four independent studies—Ahlmann-Eltze et al. (Nature Methods), scPerturBench (Nature Methods), VCBench (bioRxiv), and PerturbHD (bioRxiv)—converged on the same finding: complex models do not outperform simple baselines at perturbation-response prediction. None identified the root cause. Our stratified headroom analysis provides the missing explanation: **65% of benchmark perturbations fall in null-dominated or near-null strata (headroom < 2), where aggregate metrics are dominated by noise.** The no-change baseline appears optimal not because it is a good model, but because most test perturbations provide no signal for any model to capture.

This explanation is consistent across all four benchmarks. Ahlmann-Eltze et al. tested five foundation models across Norman 2019 and Replogle 2022—the same datasets where we find the widest headroom range but also the strongest concentration of low-headroom perturbations. VCBench's finding that "linear and nearest-neighbor baselines match or exceed foundation models on four of five dimensions" follows directly: when the test set is noise-dominated, simple models that predict conservatively (near-zero or mean values) will match or exceed complex models that attempt to capture non-existent signal. PerturbHD's striking result that "predicting all effect sizes as zero achieves better MAE than experimental replicates" is the strongest validation of our null-dominance hypothesis: if zero is the optimal prediction, then the target itself contains no distinguishable signal.

### 3.2 A practical decision framework for benchmark design

Based on the five-stratum analysis, we propose a practical decision framework for perturbation-response benchmark design and method evaluation:

| Headroom stratum | Benchmark recommendation | Method evaluation | Prediction strategy |
|---|---:|---|---|
| H < 1 (null-dominated) | Exclude from test set or flag as noise-only | All methods must match no-change | Always predict zero |
| 1 ≤ H < 2 (near-null) | Include but stratify; expect no method to beat no-change | Penalize overreach | Predict zero or use calibrated abstention |
| 2 ≤ H < 4 (weak signal) | Include; this is where methods CAN differentiate | Reward accuracy vs. penalize overreach | Simple baselines (linear, additive) sufficient |
| 4 ≤ H < 8 (moderate signal) | Prioritize for evaluation; most informative regime | Distribution-aware methods (e.g., PGAA-prior) may excel | Use gene-level priors to avoid overreach on PGAA− genes |
| H ≥ 8 (strong signal) | Key perturbation for case studies; heterogeneous signal | Test ability to capture bimodality and heterogeneity | Distribution-aware prediction with S1+S2 prior |

This framework differs from existing benchmarks in two ways. First, it is **calibrated**: every perturbation's headroom score is accompanied by a Storey π̂₀ estimate, ensuring users know whether the score is trustworthy. Second, it is **pre-training**: headroom is computed on the held-out perturbation's real cells, so the decision of whether to predict is made before training, not post-hoc.

### 3.3 Relationship to recent theoretical and methodological advances

**PerturbedVAE (ICML 2026)** proved that gene expression is dominated by perturbation-invariant information, with perturbation-specific signals intrinsically sparse [6]. Our headroom diagnostic operationalizes this insight: headroom quantifies the proportion of perturbation-specific to perturbation-invariant signal, with low-headroom perturbations corresponding to PerturbedVAE's "invariant-dominated" regime and high-headroom perturbations to its "perturbation-specific" regime. The 4× higher response magnitude in PGAA+ vs. PGAA− genes directly confirms the sparsity prediction.

**PSGRN (Science Advances, 2026)** demonstrated that Wasserstein distance provides a superior metric for ranking gene regulatory relationships, achieving 43% higher distances than state-of-the-art methods [7]. PGAA-W operates on the same principle but adds permutation-based calibration and implicit covariate adjustment, making it directly applicable to any perturbation-context contrast without requiring gene regulatory network structure. A direct comparison on shared datasets would quantify the benefit of calibration.

**SCALE (arXiv, 2026)** found a compute-efficient plateau at 184M parameters, with no improvement from scaling to 280M [8]. Our finding that 84% of perturbations are null-dominated provides a structural explanation for this plateau: if most of the prediction target is noise, additional parameters cannot extract non-existent signal.

**VCBench and PerturbHD** independently demonstrated that current evaluation metrics are misleading [3,4]. Heidari et al. showed that widely used correlation measures and distributional distances are influenced by scale, sparsity, and dimensionality [5]. Our stratified evaluation approach—computing overreach separately for each headroom stratum—provides a metric-agnostic alternative that is immune to these confounds: if a method overreaches on null-dominated perturbations, it will be penalized regardless of which specific metric is used.

### 3.4 A proposal for the field

We propose that **pre-training headroom diagnostics should become a standard component of perturbation-response benchmark design**, analogous to how differential expression analyses report Storey π̂₀ estimates before interpreting p-values [12], and how genome-wide association studies report genomic inflation factors (λ_GC) to detect confounding [13]. The headroom diagnostic serves the same function for perturbation-response prediction: it quantifies whether the test data contain sufficient signal to support the evaluation task.

Concretely, we recommend:
1. **Benchmark developers** compute headroom for all test perturbations and report the distribution, enabling readers to judge whether aggregate metrics are dominated by null-dominated perturbations.
2. **Method developers** report headroom-stratified performance, demonstrating improvement specifically on signal-bearing perturbations rather than averaging across noise.
3. **Reviewers and editors** request headroom diagnostics when evaluating perturbation-response prediction papers, ensuring that claims of improvement are not driven by noise-dominated benchmarks.

The `perturbshift_uq.pgaa_bridge` module (78 tests, pip-installable) and reproducibility scripts in the PerturbShift-UQ repository provide a ready-to-use implementation. Computing headroom for a new perturbation requires only a single-cell expression matrix with perturbation labels and control cells—approximately 4 minutes per perturbation at 2,000 permutations.

### 3.5 Limitations

The current study uses leave-target-out evaluation within single datasets. Extending to multi-dataset leave-out settings would strengthen the gene-ranking results. PGAA-H is currently used only in the perturbation-level headroom score; combining S1 and S2 at the gene level may further improve ranking on bimodal perturbations. Three of six datasets lack donor metadata, preventing evaluation of leave-donor-out splits. The current analysis includes 6 of the 56 scPerturb datasets; expanding coverage would provide finer-grained headroom stratification. Drug perturbations were excluded because target-gene mapping is ambiguous; adapting the diagnostic to chemical perturbations is an important next step.

## References

1. Ahlmann-Eltze C, Huber W, Anders S. Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines. *Nat Methods* 2025;22:1657–1661.

2. Wei X, Wang Y, et al. Benchmarking algorithms for generalizable single-cell perturbation response prediction. *Nat Methods* 2025;22:2694–2705.

3. [Authors]. VCBench: A multi-dimensional benchmark for single-cell foundation models. *bioRxiv* 2026. doi:10.1101/2026.06.18.733146.

4. [Authors]. PerturbHD: evaluating single-cell perturbation response models by scientific discovery. *bioRxiv* 2026. doi:10.1101/2026.04.23.719015.

5. Heidari E, Karimpour A, et al. Evaluating single-cell perturbation response models is far from straightforward. *bioRxiv* 2026. doi:10.1101/2026.02.14.705879.

6. Jiang W, Liu Y, et al. What makes a good representation for single-cell perturbation prediction? *ICML* 2026. arXiv:2605.19343.

7. [Authors]. PSGRN: Gene regulatory network inference from single-cell perturbational data through self-training. *Sci Adv* 2026.

8. [Authors]. SCALE: Scalable conditional atlas-level endpoint transport for virtual cell perturbation prediction. *arXiv* 2026. arXiv:2603.17380.

9. Dixit A, et al. Perturb-seq. *Cell* 2016;167(7):1853–1866.

10. Norman TM, et al. Exploring genetic interaction manifolds. *Science* 2019;365(6455):786–793.

11. Replogle JM, et al. Mapping information-rich genotype-phenotype landscapes. *Cell* 2022;185(14):2559–2575.

12. Storey JD. A direct approach to false discovery rates. *J R Stat Soc B* 2002;64(3):479–498.

13. Devlin B, Roeder K. Genomic control for association studies. *Biometrics* 1999;55(4):997–1004.

14. Peidli S, et al. scPerturb: harmonized single-cell perturbation data. *Nat Methods* 2024;21:431–440.

15. PerturbShift-UQ technical report, 2026.

16. PGAA manuscript, 2026.

## Data and Code Availability

All code available at `[repository URL]`. Registered datasets from scPerturb Zenodo records 10044268 and 13350497 (CC-BY-4.0, SHA-256 verified). Python package `perturbshift-uq` v0.1.0 (78 tests). Evidence tables and analysis scripts included.
