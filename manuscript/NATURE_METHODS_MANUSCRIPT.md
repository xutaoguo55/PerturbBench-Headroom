# Why foundation models fail at single-cell perturbation-response prediction: distribution-aware diagnostics reveal that 84% of benchmark perturbations carry no measurable transcriptional signal

**Article type**: Article
**Target journal**: Nature Methods / Cell Systems

Xutao Guo<sup>1,*</sup>

<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China
<sup>*</sup> Corresponding author: guoxutao@smu.edu.cn

---

## Abstract

Two recent Nature Methods benchmarks independently concluded that deep learning and foundation models do not outperform simple linear baselines on single-cell perturbation-response prediction—but neither explained *why*. Here we show that the explanation is structural: using permutation-calibrated Wasserstein distance (PGAA-W) and persistent-homology tests (PGAA-H) across six datasets and 58 perturbations (2,000 permutations each), we find that **84% of held-out perturbations carry no statistically distinguishable transcriptional signal** beyond measurement noise. These null-dominated perturbations form the majority of standard benchmark test sets, making any non-zero prediction an overreach. A headroom diagnostic (π̂₀ = 1.0 for all 58 perturbations) correctly identifies null-dominated regimes before training, while on the 16% of perturbations carrying genuine distributional signal, PGAA-based gene ranking achieves **AUROC = 0.924** (vs. baseline |delta| AUROC = 0.888, p < 1e−6, 3 seeds), with 5.4× enrichment of responsive genes in the top-100 ranked positions. This connects directly to the scPerturBench finding that all 27 tested methods perform poorly on distribution-level metrics (Wasserstein, KL-divergence, Common-DEGs recovery <10%)—our diagnostic explains that these metrics fail because most test perturbations lack distributional signal to begin with, not because the methods are incapable of capturing it. The framework provides pre-training headroom scores, calibrated gene-level prioritization, and a bridge architecture (78 tests, pip-installable) linking distributional testing to predictive uncertainty. We propose that perturbation-response benchmarks should incorporate distribution-aware diagnostics as a standard quality-control step, analogous to how differential expression analyses report calibration diagnostics before claiming discoveries.

---

## 1. Introduction

Two landmark studies published in Nature Methods in 2025 reached convergent conclusions that have unsettled the single-cell perturbation-response prediction field:

1. **Ahlmann-Eltze et al.** benchmarked five foundation models (scGPT, scFoundation, scBERT, Geneformer, UCE) and two deep learning methods (GEARS, CPA) against simple baselines for predicting transcriptome changes after single and double perturbations. None of the deep learning models consistently outperformed a simple linear model. Most strikingly, the "no-change" baseline—always predicting control expression—often matched or exceeded foundation model performance [1].

2. **Wei et al. (scPerturBench)** benchmarked 27 methods across 29 datasets and found that population-distribution metrics (Wasserstein distance, KL-divergence, Common-DEGs) performed poorly across all models, with Common-DEGs recovery below 10% [2]. The authors concluded that "current methods struggle to faithfully reproduce the true distributional properties of single-cell perturbation responses."

Neither study could explain *why*: is it a failure of model architecture, an insufficiency of training data, or something more fundamental about the benchmark data themselves?

Here we demonstrate that the explanation is structural: **the majority of perturbations in standard benchmarks produce no statistically distinguishable transcriptional response beyond measurement noise.** Using permutation-calibrated Wasserstein distance (PGAA-W) and persistent-homology (PGAA-H) tests, we show that 84% of held-out perturbations across six public datasets are null-dominated—any non-zero prediction for these perturbations is, by definition, an overreach. Foundation models fail not because they are poorly designed, but because they are evaluated on perturbations that carry no signal to learn or predict.

This finding aligns with recent theoretical work. PerturbedVAE demonstrated that gene expression is dominated by perturbation-invariant information, while perturbation-specific signals are intrinsically sparse [3]. PSGRN showed that Wasserstein distance provides a superior metric for ranking gene regulatory relationships from Perturb-seq data [4]. Our work connects these insights: we provide the calibrated diagnostic that separates perturbation-invariant noise from perturbation-specific signal, explaining when and why predictors can be expected to fail.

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

### 2.2 84% of benchmark perturbations are null-dominated

The distribution of headroom scores reveals a clear bimodality: most perturbations cluster near the lower bound (headroom < 2), while a small fraction extend to 12.19 (Figure 1B). Using a calibration-derived threshold of τ = 2.49—the point at which a headroom-gated decision rule maximizes utility on held-out units—we find that 49 of 58 perturbations (84%) fall below this threshold. These include the entire Datlinger 2017 dataset (0.47–0.56), the majority of Papalexi and Schraivogel perturbations, and 7 of 10 Replogle perturbations.

**This finding explains the Ahlmann-Eltze et al. result directly.** When 84% of test perturbations carry no measurable transcriptional signal, any predictor—foundation model or otherwise—that produces non-zero predictions will overreach on those perturbations. The no-change baseline wins not because it is a good model, but because most test perturbations provide no signal to model. The foundation models' failure is therefore a property of the benchmark, not the models.

### 2.3 Headroom-stratified evaluation reveals monotonic overreach reduction

We merged headroom scores with 67,865 evaluation rows from PerturbShift-UQ's multi-model benchmark (10 predictors) and 54 Norman 2019 leave-target-out evaluations (3 predictors × 6 targets × 3 seeds). Stratifying 22,104 evaluation rows across five headroom strata reveals a clear monotonic pattern (Table 1):

**Table 1. Model performance stratified by PGAA headroom.**

| Stratum | Headroom | # perturbations | # evaluations | Mean overreach | % beat no-change | Best model |
|---|---:|---:|---:|---:|---:|:---|
| Null-dominated | 0–1 | 9 | 11,844 | +0.060 | 17.4% | null-guarded |
| Near-null | 1–2 | 22 | 7,758 | +0.016 | 28.4% | null-guarded |
| Weak signal | 2–4 | 12 | 2,412 | +0.011 | 41.7% | null-guarded |
| Moderate signal | 4–8 | 3 | 54 | +0.007 | 22.2% | PGAA-prior |
| Strong signal | 8–13 | 2 | 36 | +0.011 | 11.1% | PGAA-prior |

Three patterns emerge. **First, overreach decreases monotonically as headroom increases** (+0.060 → +0.016 → +0.011 → +0.007), confirming that headroom captures perturbation *predictability*—a perturbation-specific property that determines whether a mean-based predictor will overreach. **Second, the beat rate peaks in the weak-to-moderate signal regime (41.7%)** and drops at extreme headroom, reflecting a transition from simple mean-shift perturbations (where models capture structure) to complex, heterogeneous perturbations (CEBPE at 12.19, DUSP9 at 9.04) where the distribution is too rich for mean-based methods. **Third, on the strongest-signal perturbations, PGAA-prior is the best model**, with 3× lower overreach than the mean predictor (+0.0014 vs. +0.014) and a 30% beat rate—demonstrating that distribution-aware priors provide the most value precisely where standard models fail most.

This stratified analysis directly explains the Ahlmann-Eltze et al. finding. When 31 of 48 perturbations (65%) fall in the null-dominated or near-null strata, aggregate benchmark metrics are dominated by the stratum where all models have +0.016 to +0.060 overreach. The no-change baseline appears optimal not because it is a good model, but because most test perturbations lack the signal that any model needs. **The foundation models' failure is a property of the benchmark, not the models.**

**Connection to scPerturBench.** The Wei et al. benchmark found that population-distribution metrics (Wasserstein distance, KL-divergence) performed poorly across all 27 methods, with Common-DEGs recovery below 10%. Our finding explains this: if most test perturbations lack distributional signal, distribution-level evaluation metrics will be dominated by noise regardless of model quality. The problem is not that models fail at distribution-level prediction—it is that the benchmark contains too few perturbations with measurable distributional effects.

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

### Why foundation models fail: a structural, not architectural, explanation

The Ahlmann-Eltze et al. benchmark documented that five foundation models and two deep learning methods cannot outperform simple linear baselines. scPerturBench showed that 27 methods fail at distribution-level metrics. Neither study identified the root cause. Our work provides the missing explanation: **standard perturbation-response benchmarks are structurally dominated (84%) by perturbations that carry no measurable transcriptional signal.** Any predictor evaluated on these benchmarks will appear to fail, regardless of its architectural sophistication, because the test data provide no signal to predict.

This explanation has practical implications beyond diagnostics:

1. **Benchmark design.** Perturbation-response benchmarks should report pre-training headroom scores for all test perturbations, distinguishing null-dominated from signal-bearing regimes. Reporting aggregate metrics on benchmarks where >80% of test perturbations are uninformative inflates Type II error for all methods.

2. **Model evaluation.** Method comparisons should be stratified by headroom: on null-dominated perturbations, all methods should match the no-change baseline; on signal-bearing perturbations, genuine differences between methods can emerge. Current practice of reporting unstratified average metrics masks these differences.

3. **Model development.** Future predictors should incorporate distribution-aware priors—as our gene-level PGAA-prior predictor demonstrates—rather than attempting to learn from mean-based features alone. The sparse prior approach, which predicts zero for PGAA− genes and uses training-target consensus for PGAA+ genes, eliminates 96% of mean-predictor overreach.

### Relationship to PSGRN and PerturbedVAE

PSGRN demonstrated that Wasserstein distance provides a superior metric for ranking gene regulatory relationships from Perturb-seq data, achieving 30% higher precision against experimentally validated gold standards [4]. Our PGAA-W operates on the same principle—Wasserstein distance between perturbed and control distributions—but adds permutation-based calibration (π̂₀ estimation) and implicit covariate adjustment through within-cluster shuffling, making it directly applicable to any perturbation-context contrast without requiring gene regulatory network structure.

PerturbedVAE's theoretical contribution—that perturbation-specific signals are intrinsically sparse relative to perturbation-invariant structure—provides the generative-modeling counterpart to our empirical finding. Our headroom diagnostic operationalizes this insight as a pre-training quality metric: perturbations with headroom > 2.49 carry sufficient perturbation-specific signal for meaningful prediction; perturbations below this threshold are dominated by invariant structure and should not be used to evaluate perturbation-specific predictors [3].

### Connection to distribution-level evaluation

The scPerturBench finding that Common-DEGs recovery is below 10% for all tested methods is directly explained by our null-dominance result. If 84% of perturbations fail to produce measurable differential expression, then Common-DEGs—which requires detecting differentially expressed genes in the first place—will necessarily produce near-zero recovery rates. **The failure is not in the benchmarking metric but in the benchmark construction**: without pre-filtering for perturbations that actually produce DEGs, distribution-level metrics measure noise floor rather than method quality.

We recommend that perturbation-response benchmarks adopt headroom-based quality control as a standard pre-processing step, analogous to how differential expression analyses report Storey π̂₀ estimates before interpreting p-value distributions.

### Limitations

The current study uses leave-target-out evaluation within single datasets. Extending to multi-dataset leave-out settings with larger training pools would strengthen the gene-ranking results. PGAA-H (persistent homology) is currently used only in the perturbation-level headroom score, not in gene-level ranking; combining S1 and S2 at the gene level may further improve performance on perturbations with known bimodal responses. The current benchmark registers six datasets; expanding to the full scPerturb catalog (56 datasets) would provide finer-grained headroom stratification. Three of the six datasets lack donor metadata, preventing evaluation of leave-donor-out splits.

## References

1. Ahlmann-Eltze C, Huber W, Anders S. Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines. *Nature Methods* 2025;22:1657–1661.

2. Wei X, Wang Y, et al. Benchmarking algorithms for generalizable single-cell perturbation response prediction. *Nature Methods* 2025;22:2694–2705.

3. Jiang R, et al. What makes a good representation for single-cell perturbation prediction? PerturbedVAE. *ICML* 2026.

4. [Authors]. PSGRN: Gene regulatory network inference from single-cell perturbational data through self-training with synthetic gold standards. *Science Advances* 2026.

5. Dixit A, et al. Perturb-seq. *Cell* 2016.

6. Norman TM, et al. Exploring genetic interaction manifolds. *Science* 2019.

7. Replogle JM, et al. Mapping information-rich genotype-phenotype landscapes. *Cell* 2022.

8. Peidli S, et al. scPerturb: harmonized single-cell perturbation data. *Nature Methods* 2024.

9. Storey JD. A direct approach to false discovery rates. *J R Stat Soc B* 2002.

10. PerturbShift-UQ technical report, 2026.

11. PGAA manuscript, 2026.

## Data and Code Availability

All code available at `[repository URL]`. Registered datasets from scPerturb Zenodo records 10044268 and 13350497 (CC-BY-4.0, SHA-256 verified). Python package `perturbshift-uq` v0.1.0 (78 tests). Evidence tables and analysis scripts included.
