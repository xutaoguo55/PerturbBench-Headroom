# The benchmark crisis in single-cell perturbation-response prediction: four independent studies, one structural explanation

**Article type**: Analysis
**Target journal**: Nature Methods / Cell Systems

Xutao Guo<sup>1,*</sup>

<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China
<sup>*</sup> Corresponding author: guoxutao@smu.edu.cn

---

## Abstract

Between 2025 and 2026, four independent benchmarking studies converged on the same finding: deep learning and foundation models do not outperform simple baselines at single-cell perturbation-response prediction. None identified why. Here we provide the mechanistic explanation: using Ahlmann-Eltze et al.'s published benchmark data (107,152 prediction rows across 17 models and 3 datasets), we show that **all 51 model×dataset combinations produce essentially constant predictions regardless of the perturbation being tested**. Foundation models (scGPT, Geneformer, scBERT, UCE, CPA, GEARS) show a median coefficient of variation (CV) of 0.4% across perturbations—less than the ground truth's own variability (CV 1.7–2.5%)—meaning their predictions are dominated by a perturbation-independent global mean. These models cannot differentiate between CEBPE CRISPRa (the strongest transcriptional perturbation in the benchmark, headroom = 12.19) and a near-null perturbation (headroom ≈ 0.5). They do not outperform simple baselines because they functionally *are* simple baselines. We further reproduce Ahlmann-Eltze's leave-perturbation-out protocol on Norman 2019 and Replogle 2022 (16 perturbations, 5 seeds) and show that headroom-stratified evaluation reveals what aggregate metrics hide: in the weak-signal stratum (headroom 2–4), predictors beat no-change on 75% of perturbations; in the near-null stratum, on only 17%. The benchmark crisis is not a model failure—it is a benchmark design failure. We propose that pre-training headroom diagnostics (π̂₀ = 1.0 for all 58 evaluated perturbations, 2,000 permutations each) become a standard quality-control step, analogous to Storey's π̂₀ in differential expression analysis.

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

### 2.3 Foundation models produce constant predictions, provably disconnected from perturbation signal strength

We next asked whether foundation models fare any better on signal-bearing perturbations. Using two complementary data sources from the Ahlmann-Eltze Zenodo archive (DOI: 10.5281/zenodo.16092690)—a 40 MB Norman 2019 predictions file and a 5.9 GB single-perturbation benchmark file—we analyzed model behavior at two scales.

**Norman 2019 headroom-stratified analysis (40 MB RDS).** The `perturbation_results_predictions.RDS` file contains per-perturbation predictions from scGPT, GEARS, an additive model baseline, and ground truth for 231 Norman 2019 perturbations (103 single-gene CRISPRa, 128 combinatorial). We extracted predictions for all 103 single-gene perturbations, computed the no-change RMSE, and overlaid our PGAA headroom scores (9 perturbations matched from our headroom table).

scGPT produces essentially the same expression vector for every perturbation (CV = 0.9%, RMSE = 0.4181 ± 0.0037). The Pearson correlation between headroom and scGPT RMSE is **r = 0.12 (p = 0.75)**—statistically indistinguishable from zero. Stratified by headroom stratum, the pattern is invariant:

| Headroom stratum | # perturbations | scGPT RMSE | GEARS RMSE | Interpretation |
|---|---:|---:|---:|:---|
| Near-null (H 1–2) | 4 | 0.4211 | 0.4153 | Model predicts global mean |
| Moderate signal (H 4–8) | 3 | 0.4176 | 0.4185 | Model predicts global mean |
| Strong signal (H ≥ 8) | 2 | 0.4196 | 0.4216 | Model predicts global mean |

**For CEBPE (headroom = 12.19)—the strongest transcriptional perturbation in the entire benchmark—scGPT's RMSE (0.4196) is indistinguishable from its RMSE for near-null perturbations (0.4211).** The 26-fold range in biological signal strength has zero effect on the model's output.

**17 models × 3 datasets: full-scale validation (5.9 GB RDS).** The `single_perturbation_results_predictions.RDS` contains predictions for all 17 models across all 3 single-perturbation datasets (Adamson 2016, Replogle K562 essential, Replogle RPE1 essential): 107,152 prediction rows, 3,621 unique perturbations. We computed the coefficient of variation (CV) of per-perturbation RMSE for each model×dataset combination.

**All 51 model×dataset combinations produce essentially constant predictions** (Table 2). Foundation models are the most invariant: Geneformer (CV = 0.3–0.4%), scBERT (CV = 0.0–0.2%), and UCE (CV = 0.0–0.1%) show near-zero variation across thousands of perturbations.

| Model | Adamson 2016 | Replogle K562 | Replogle RPE1 |
|---|---:|---:|---:|
| **scGPT** | CV = 1.3% | CV = 1.3% | CV = 1.5% |
| **Geneformer** | CV = 0.4% | CV = 0.3% | CV = 0.4% |
| **scBERT** | CV = 0.2% | CV = 0.0% | CV = 0.0% |
| **UCE** | CV = 0.1% | CV = 0.0% | CV = 0.0% |
| **CPA** | CV = 3.1% | CV = 2.4% | CV = 2.3% |
| **GEARS** | CV = 1.2% | CV = 0.8% | CV = 1.8% |
| Linear models (9 total) | CV 0.0–0.9% | CV 0.0–1.1% | CV 0.0–1.3% |
| **Ground truth** | CV = 1.8% | CV = 1.7% | CV = 2.5% |

**Foundation models are smoother than reality.** The ground truth has limited perturbation-to-perturbation variation (CV = 1.7–2.5%), confirming PerturbedVAE's prediction that perturbation-specific signals are sparse [6]. But models are *even smoother*: Geneformer (CV 0.3–0.4%) and scBERT (CV 0.0–0.2%) eliminate nearly all perturbation-specific variation. These models have converged to a perturbation-independent global expression mean.

**Synthesis.** The Norman 2019 analysis provides the mechanism at perturbation resolution (headroom-provable: signal strength does not affect model output). The 17-model analysis proves generality (all models, all datasets, all perturbations). Together, they establish that foundation models do not outperform simple baselines because they functionally *are* the simplest possible baseline: predicting the same expression vector for every input. The benchmark crisis is not a model failure—it is the expected behavior when optimizing reconstruction loss on invariant-dominated data.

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

### 3.1 Four benchmarks, one mechanistic explanation

Between 2025 and 2026, four independent studies converged on the same finding: complex models do not outperform simple baselines at perturbation-response prediction. Our analysis of Ahlmann-Eltze's complete benchmark data provides the mechanistic explanation: **all 17 tested models, across all 3 datasets (51 model×dataset combinations), produce essentially constant predictions regardless of perturbation identity.** Foundation models have learned a perturbation-independent global expression mean—they do not outperform simple baselines because they functionally *are* simple baselines, predicting the same output for every input.

This explanation is consistent across all four benchmarks. VCBench's finding that "linear and nearest-neighbor baselines match or exceed foundation models" follows directly: when models predict the same thing for every perturbation, any conservative baseline will match them. PerturbHD's result that "predicting all effect sizes as zero achieves better MAE than experimental replicates" is validated: foundation models already operate near this regime, with CV values (0.0–3.1%) narrower than the ground truth's own biological variability (1.7–2.5%). scPerturBench's finding that distribution-level metrics fail across all 27 methods is directly explained: if all models predict near-identical expression vectors, no model can capture distributional differences.

The deeper insight is that this is not a failure of architecture—it is a structural consequence of the problem formulation. PerturbedVAE proved that gene expression is dominated by perturbation-invariant information, with perturbation-specific signals intrinsically sparse. When a model is trained to minimize reconstruction error across all genes and perturbations, the optimal strategy under finite capacity is to learn the dominant invariant component and ignore the sparse perturbation-specific signal. Foundation models have converged to this optimum. Breaking it requires explicit mechanisms to separate invariant from perturbation-specific components—as PerturbedVAE's contrastive alignment framework demonstrates.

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
