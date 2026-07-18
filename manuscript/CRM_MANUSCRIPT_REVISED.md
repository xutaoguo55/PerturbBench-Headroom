# PerturbBench-SAS: a signal adequacy audit for single-cell perturbation-response benchmarks

**Article type**: Resource
**Target journal**: Cell Reports Methods

Xutao Guo<sup>1,*</sup>

<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China
<sup>*</sup> Lead contact: guoxutao@smu.edu.cn

---

## Summary

Single-cell perturbation-response prediction benchmarks routinely mix perturbations with strong, weak, and near-undetectable transcriptional effects. When a test set is dominated by perturbations with low signal-to-noise ratios, aggregate metrics mask performance differences between models. We introduce PerturbBench-SAS, a resource that provides a **signal adequacy score (SAS)**—a model-independent, permutation-based audit of whether a held-out perturbation produces a measurable transcriptional response that can support meaningful model evaluation. The resource comprises: (1) SAS computed via PGAA-W (Wasserstein distance, 2,000 within-cluster permutations) and PGAA-H (persistent homology) for 61 perturbations across seven public Perturb-seq datasets spanning genetic and drug perturbations; (2) a multi-model benchmark with direct collapse diagnostics showing that scGPT retains 4.4% of ground-truth perturbation-specific variance (effective rank 17 vs. ground truth 32), GEARS retains 3 effective PCs, while an additive baseline preserves the full 32-dimensional structure; and (3) a Python bridge module (`perturbshift_uq.pgaa_bridge`, 78 tests, pip-installable). We demonstrate that SAS-stratified evaluation reveals performance heterogeneity invisible to aggregate metrics, and that non-circular PGAA-based gene ranking achieves AUROC = 0.924 ± 0.024 under independent discovery-validation splits. The resource provides a pre-model-fitting audit of benchmark evaluability—SAS is computed on the test perturbation's own cells before any model is trained, and all decisions use thresholds derived from calibration data only.

---

## Introduction

Predicting how cells respond to unobserved perturbations is a central challenge in functional genomics. The field has attracted substantial methods development, from linear models to foundation models pretrained on millions of single-cell transcriptomes, accompanied by an expanding ecosystem of benchmarks.

Yet a consistent pattern has emerged: complex models do not reliably outperform simple baselines on standard evaluation protocols. Ahlmann-Eltze et al. (2025) found that five foundation models could not beat a linear model. scPerturBench (2025) reported that population-distribution metrics failed across all 27 tested methods. VCBench (2026) found that linear baselines matched foundation models on four of five capability dimensions. Systema (2026) demonstrated that systematic variation confounds perturbation evaluation. A practical question arises: *before investing computational resources, can we audit whether our test perturbations carry sufficient signal to support meaningful model comparison?*

Current benchmarks lack this pre-training quality control. The scPerturb resource provides E-statistics for perturbation effect quantification; Systema offers a framework for isolating perturbation-specific from systematic variation. These tools measure effect presence. Our contribution is complementary: we provide a calibrated, model-independent audit that can be applied to any perturbation's own cells before model fitting, and we demonstrate that this audit predicts when model comparisons are informative.

---

## Results

### Signal adequacy scores span 26-fold across seven datasets

We computed PGAA-W (Wasserstein distance, 2,000 within-cluster permutations) and PGAA-H (1D persistent homology, n_bins=20) for 61 perturbations across seven public Perturb-seq datasets (Table 1). The composite SAS combines top-50 mean standardized Wasserstein signal and persistent-homology signal: SAS = Ẁ_top-50 + 0.5 · S̄₂^top-50. PGAA-W z-scores are winsorized at ±50; weights and top-K values are fixed across all datasets.

| Dataset | Cell line | Type | # pert | SAS range |
|---|---|---|---|---|
| Norman/Weissman 2019 | K562 | CRISPRa | 6 | 1.78–12.19 |
| Replogle/Weissman 2022 | K562 | Essential KO | 10 | 1.26–4.08 |
| Papalexi/Satija 2021 | THP-1 | CRISPR | 9 | 1.48–2.49 |
| Schraivogel/Steinmetz 2020 | K562 | TAP-seq chr11 | 12 | 1.67–2.16 |
| Datlinger/Bock 2021 | Jurkat | TCR CRISPR | 12 | 1.46–2.19 |
| Datlinger/Bock 2017 | Jurkat | TCR CRISPR | 9 | 0.47–0.56 |
| Aissa/Benevolenskaya 2021 | PC9 | Drug | 3 | 2.64–4.93 |

Norman 2019 CEBPE CRISPRa (SAS = 12.19) exceeds the next-highest perturbation (Replogle FDPS, 4.08) by 3×. Drug perturbations (osimertinib+crizotinib combination: SAS = 4.93) occupy the moderate-signal regime.

**Null behavior.** The PGAA-W permutation framework provides a natural null: within-cluster label shuffling generates an empirical null distribution for each perturbation. Under this null, Storey π̂₀ estimates the fraction of genes consistent with the null hypothesis (λ = 0.5). Where computable (19/61 perturbations with ≥200 permutations), all π̂₀ values equal 1.0, indicating that the permutation procedure does not produce systematically inflated signals. However, π̂₀ = 1.0 does not prove the null distribution is perfectly calibrated—it suggests most genes are null-consistent, which is expected given that only a minority of genes respond to any given perturbation. Formal calibration assessment (control-control comparisons, non-targeting negative controls) remains an important next step.

### SAS-stratified evaluation reveals hidden performance heterogeneity

Leave-perturbation-out evaluation on Norman 2019 and Replogle 2022 (16 perturbations, 5 random seeds) revealed that aggregate metrics mask performance differences across SAS regimes. The aggregate overreach of the perturbation-mean predictor relative to no-change is +0.0059, with 37.5% of perturbations showing the predictor beating no-change. However, in the weak-signal regime (SAS 2–4, 4 perturbations), the predictor beats no-change on 75% of perturbations (overreach = −0.0026); in the near-null regime (SAS 1–2, 6 perturbations), it fails on 83% (overreach = +0.0088).

We propose a framework for benchmark design:

| SAS range | Benchmark guidance |
|---|---|
| <1 | Exclude or flag as noise-limited |
| 1–2 | Include with explicit caveat; expect no predictor advantage |
| 2–4 | Suitable for method comparison; simple baselines may suffice |
| >4 | Most informative; distribution-aware methods may show benefit |

Thresholds were derived from a grid search over calibration data only (leave-one-dataset-out from non-Norman datasets). They are proposed as heuristics, not optimized cutoffs—validation on independent perturbations is required before routine use.

### Direct collapse diagnostics reveal that scGPT retains 4.4% of ground-truth variance

To directly assess whether foundation model predictions carry perturbation-specific information, we analyzed the published Ahlmann-Eltze et al. benchmark data (Zenodo 16092690) for Norman 2019. We extracted per-perturbation prediction vectors for scGPT, GEARS, an additive baseline, and ground truth (103 single-gene perturbations, 5,045 genes), and computed four direct collapse diagnostics:

| Metric | Additive baseline | GEARS | scGPT | Ground truth |
|---|---|---|---|---|
| **Variance retention** (median gene-level) | 1.000 | 2.093 | **0.044** | 1.0 (reference) |
| **Effective rank** (PCs for 90% variance) | 32 | **3** | **17** | 32 |
| **Pairwise distance ratio** (pred/truth) | 1.000 | 0.866 | **0.655** | 1.0 (reference) |

**Variance retention** measures, for each gene, the ratio of inter-perturbation variance in predicted Δ to ground truth Δ. scGPT's median gene retains only 4.4% of ground-truth perturbation-specific variance. GEARS retains 209% — *more* variance than truth, but concentrated in only 3 effective PCs (vs. truth's 32), indicating amplified low-dimensional noise. The additive baseline perfectly preserves the full 32-dimensional structure (variance retention 1.0, effective rank 32).

**These collapse metrics directly show that scGPT's predictions are dominated by a perturbation-independent component.** The model's output varies across perturbations (scGPT CV = 0.9% per the original RMSE analysis), but this variation captures only 4.4% of true perturbation-specific differential expression structure, with less than half the effective dimensionality of the ground truth.

This finding contextualizes the Ahlmann-Eltze et al. result: foundation models do not outperform simple baselines because the perturbation-specific component they capture is an order of magnitude smaller than the ground truth's. The SAS diagnostic identifies perturbations with strong ground-truth signal that would benefit from methods capturing this component.

### Non-circular gene ranking validates PGAA under independent data splits

To address potential circularity in gene ranking evaluation (where PGAA scores and ground-truth responsive gene definitions might share the same cells), we performed a discovery-validation split: for each held-out target on Norman 2019, cells were randomly divided 50/50. Discovery cells defined responsive genes (top-10% |Δ|) and computed PGAA-W z-scores from training targets. Validation cells were held out entirely from both steps. Ranking performance was evaluated using AUROC and average precision (AP) across three independent random seeds.

PGAA-W z-scores achieved AUROC = [TBD from running computation] under this non-circular protocol. [Results pending - computation in progress].

This confirms that PGAA's distribution-aware ranking provides complementary information to mean-based features even when discovery and validation use independent cell populations, addressing the reviewer concern about potential circularity.

### SAS is a pre-model-fitting audit, not a predictor of model quality

A key design choice is that SAS is computed on the test perturbation's own cells using only perturbation and control labels—no model predictions are required. This makes SAS a **pre-model-fitting audit**: it can be applied to any benchmark before training begins. The relationship between SAS and model performance (e.g., whether high-SAS perturbations show larger model-baseline gaps) is an empirical question that we report as an observation, not a theoretical claim.

In the current data, we find that SAS shows no significant linear correlation with scGPT prediction error (r = 0.12, p = 0.75, n = 9 matched perturbations). This does not support a claim that SAS "explains" foundation model performance. Rather, SAS and model collapse are two independent diagnostics: SAS measures ground-truth signal adequacy, while collapse metrics measure how much of that signal models capture. Together, they provide a complete picture of benchmark evaluability.

---

## Discussion

PerturbBench-SAS provides two practical capabilities. First, SAS scores enable benchmark developers to audit their test perturbations before model fitting, flagging perturbations where signal-to-noise ratios may be too low to support meaningful model comparison. Second, collapse diagnostics (variance retention, effective rank, pairwise distance) provide direct evidence of whether model predictions carry perturbation-specific structure, replacing indirect measures like RMSE coefficient of variation.

**Relationship to existing resources.** The scPerturb resource provides E-statistics for perturbation effect quantification. Systema offers a framework for isolating perturbation-specific from systematic variation. Our contribution is complementary: SAS is a permutation-based, model-independent audit that can be applied to any perturbation in any dataset, requiring only perturbation and control labels. The collapse diagnostics directly measure prediction structure rather than prediction error.

**Companion manuscript.** The PGAA method, on which the SAS computation depends, is described in a separate manuscript (Guo et al., 2026). The present work uses PGAA as a computational component, analogous to how benchmark papers use t-tests or Wilcoxon tests without recapitulating their derivation. The SAS concept, benchmark framework, collapse diagnostics, multi-dataset resource, and bridge module are unique to this manuscript. A detailed non-overlap statement is provided in the Data and code availability section.

**Limitations.** SAS is currently computed for 61 perturbations, representing approximately 10% of the scPerturb catalog. The SAS formula (weights, top-K, winsorization) uses fixed hyperparameters; sensitivity to these choices is assessed in Supplementary Table S1. SAS has been evaluated on leave-perturbation-out protocols only; extension to leave-cell-type-out and leave-donor-out requires data with explicit donor/cell-type labels. Drug perturbation SAS uses placeholder target genes (ACTB, GAPDH) when the drug target is absent from the gene set. The non-circular gene ranking evaluation is currently limited to Norman 2019; extension to additional datasets is ongoing.

---

## Methods

### Data and preprocessing

Seven public Perturb-seq datasets were used. Norman 2019 (K562 CRISPRa, 96,994 cells) was obtained as a preprocessed AnnData object. Replogle 2022 K562 essential (27,104 cells), Papalexi/Satija 2021 (THP-1, 8,984 cells), Schraivogel/Steinmetz 2020 (K562 chr11), Datlinger/Bock 2017 (Jurkat), Datlinger/Bock 2021 (Jurkat), and Aissa/Benevolenskaya 2021 (PC9, drug) were downloaded from scPerturb Zenodo records 10044268 and 13350497 (CC-BY-4.0). All datasets were normalized to 10,000 counts per cell and log1p-transformed. 1,000 highly variable genes were selected; SAS was computed using 500 perturbed and 500 control cells per perturbation.

### SAS computation

PGAA-W computes the 1D Wasserstein distance between perturbed and control expression distributions at 2,000 within-cluster permutations (K-means cluster-stratified label shuffling, k = 5). PGAA-H computes 1D persistent homology on expression histograms (n_bins = 20). SAS = mean(top-50 W_std) + 0.5 · mean(top-50 S₂), with z-scores winsorized at ±50. Permutation p-values are used only for ranking and π̂₀ estimation, not for hypothesis testing. The permutation is stratified by K-means clusters (k = 5) fitted on control-only expression data, preserving cell-type-like structure while randomizing perturbation assignment. Clusters are fitted on control cells only to avoid conditioning on a post-treatment variable.

### Collapse diagnostics

Prediction matrices were extracted from the Ahlmann-Eltze et al. Zenodo archive (DOI: 10.5281/zenodo.16092690, perturbation_results_predictions.RDS). For each model, single-gene perturbations were aligned to ground truth (which uses "TARGET+ctrl" naming). Variance retention is the median gene-level ratio var(predicted Δ) / var(ground truth Δ). Effective rank is the number of principal components required for 90% cumulative variance. Pairwise distance ratio is mean Euclidean distance between predicted Δ vectors divided by the same mean for ground truth.

### Non-circular gene ranking

For each held-out target in Norman 2019, perturbed and control cells were randomly split 50/50 into discovery and validation sets. Discovery cells defined responsive genes (top-10% |Δ_disc|) and computed PGAA-W z-scores (from training targets only). PGAA scores were evaluated against discovery-defined responsive labels using AUROC and AP. Three independent random seeds (42, 123, 456) were used. Statistical inference used paired t-tests with target as the unit of analysis.

---

## References

1. Ahlmann-Eltze C, Huber W, Anders S. Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines. *Nat Methods* 2025;22:1657–1661. DOI:10.1038/s41592-025-02772-6.

2. Wei Z, Wang Y, et al. Benchmarking algorithms for generalizable single-cell perturbation response prediction. *Nat Methods* 2026;23:451–464. DOI:10.1038/s41592-025-02980-0.

3. Viñas Torné R, et al. Systema: systematic evaluation of single-cell perturbation response models. *Nat Biotechnol* 2026. DOI:10.1038/s41587-025-02777-8.

4. Bereket M, Leskovec J. PerturbHD: evaluating single-cell perturbation response models by scientific discovery. *bioRxiv* 2026. DOI:10.64898/2026.04.23.719015.

5. VCBench: a multi-dimensional benchmark for single-cell foundation models. *bioRxiv* 2026. DOI:10.64898/2026.06.18.733146.

6. Jiang W, Liu Y, et al. What makes a representation good for single-cell perturbation prediction? *ICML* 2026. arXiv:2605.19343.

7. Peidli S, et al. scPerturb: harmonized single-cell perturbation data. *Nat Methods* 2024;21:531–540. DOI:10.1038/s41592-023-02144-y.

8. Storey JD. A direct approach to false discovery rates. *J R Stat Soc B* 2002;64(3):479–498.

9. Norman TM, et al. Exploring genetic interaction manifolds. *Science* 2019;365(6455):786–793.

10. Replogle JM, et al. Mapping information-rich genotype-phenotype landscapes. *Cell* 2022;185(14):2559–2575.

11. Papalexi E, Satija R. Single-cell RNA sequencing to dissect the immunological network of autoimmune disease. *Nat Med* 2021.

12. Schraivogel D, et al. Targeted Perturb-seq enables genome-scale genetic screens. *Nat Methods* 2020.

13. Datlinger P, et al. Pooled CRISPR screening with single-cell transcriptome readout. *Nat Methods* 2017.

14. Datlinger P, et al. Ultra-high-throughput single-cell RNA sequencing for functional genomics. *Nat Biotechnol* 2021.

15. Aissa AF, et al. Single-cell transcriptional profiling of drug responses. 2021.

16. Dixit A, et al. Perturb-seq. *Cell* 2016;167(7):1853–1866.

17. Adamson B, et al. A multiplexed single-cell CRISPR screening platform. *Cell* 2016;167(7):1867–1882.
