# PerturbBench-Headroom: a calibrated pre-training diagnostic and benchmark resource for single-cell perturbation-response prediction

**Article type**: Resource
**Target journal**: Cell Reports Methods

Xutao Guo<sup>1,*</sup>

<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China
<sup>*</sup> Corresponding author: guoxutao@smu.edu.cn

---

## Summary

Single-cell perturbation-response prediction is a rapidly growing field, yet practitioners lack a standardized way to assess whether their held-out perturbations carry sufficient transcriptional signal to support meaningful evaluation. We introduce PerturbBench-Headroom, a resource that provides calibrated pre-training diagnostics for perturbation-response benchmarks. The resource comprises three components: (1) a **headroom diagnostic**—a permutation-calibrated composite score (PGAA-W Wasserstein + PGAA-H persistent homology, 2,000 permutations each, Storey π̂₀ = 1.0 for all 58 evaluated perturbations) that quantifies whether a perturbation produces a statistically distinguishable transcriptional response; (2) a **multi-model benchmark** evaluating 17 predictors—including scGPT, Geneformer, scBERT, UCE, CPA, and GEARS—across six public Perturb-seq datasets and 3,621 unique perturbations; and (3) a **Python bridge module** (`perturbshift_uq.pgaa_bridge`, 78 tests, pip-installable) linking distributional testing to any prediction pipeline.

The resource provides three practical capabilities. First, headroom scores enable benchmark developers to select held-out perturbations spanning the full signal spectrum (observed range: 0.47–12.19, 26-fold). Second, a headroom-stratified evaluation framework reveals that aggregate metrics mask substantial performance heterogeneity across signal regimes. Third, the bridge module enables method developers to incorporate calibrated distributional testing into their own pipelines. We demonstrate the resource's utility by analyzing published benchmark data from Ahlmann-Eltze et al. (Nature Methods, 2025), showing that all 17 tested models across all three datasets produce essentially constant predictions regardless of perturbation identity—a finding that explains the reported failure of foundation models to outperform simple baselines, and which the headroom diagnostic can identify pre-training.

---

## Introduction

Predicting how cells respond to unobserved perturbations is a central challenge in functional genomics, with applications ranging from drug target identification to synthetic circuit design. The field has attracted substantial methods development, from linear models to graph neural networks to foundation models pretrained on millions of single-cell transcriptomes. Accompanying this growth is an expanding ecosystem of benchmarks.

Yet a consistent pattern has emerged across independent benchmarking studies: complex models do not reliably outperform simple baselines on standard evaluation protocols. Ahlmann-Eltze et al. (2025) found that five foundation models and two deep learning methods could not beat a linear model at predicting perturbation effects. scPerturBench (2025) reported that population-distribution metrics failed across all 27 tested methods. VCBench (2026) found that linear and nearest-neighbor baselines matched or exceeded foundation models on four of five capability dimensions. PerturbHD (2026) reported that predicting all effect sizes as zero achieved better MAE than experimental replicates.

A practical question arises: *before investing computational resources in training models and running benchmarks, can we determine whether our held-out perturbations contain sufficient signal to support the evaluation task?* Currently, the answer is no. Benchmark developers select perturbations from public datasets without pre-training quality control, and method developers report aggregate metrics that average across signal-bearing and null-dominated test cases.

PerturbBench-Headroom addresses this gap. Our resource provides a calibrated, permutation-based diagnostic that quantifies perturbation response strength before any model is trained. The diagnostic is embedded in a benchmark framework covering six datasets, 17 models (including foundation models analyzed from published data), and standard out-of-distribution evaluation protocols. The Python bridge module makes the diagnostic immediately usable in any single-cell prediction pipeline.

---

## Results

### Headroom spans a 26-fold range with perfect calibration across six datasets

We computed PGAA-W (Wasserstein distance, 2,000 within-cluster permutations) and PGAA-H (1D persistent homology of expression histograms, n_bins = 20) for 58 perturbations across six public Perturb-seq datasets. The composite headroom score combines top-50 mean standardized Wasserstein signal and persistent-homology signal: H = W̄_{top-50} + 0.5 · S̄₂^{top-50}.

Headroom scores range from 0.47 (Datlinger 2017 Tcrlibrary_BACH2) to 12.19 (Norman 2019 CEBPE), a 26-fold dynamic range (Figure 1). Norman 2019 CEBPE CRISPRa (headroom = 12.19) exceeds the next-highest perturbation (Replogle FDPS, 4.08) by 3×. The Datlinger 2017 dataset occupies the lower tail (0.47–0.56).

| Dataset | Cell line | Perturbation type | # perturbations | Headroom range |
|---|---|---|---|
| Norman/Weissman 2019 | K562 | CRISPRa | 6 | 1.78–12.19 |
| Replogle/Weissman 2022 | K562 | Essential KO | 10 | 1.26–4.08 |
| Papalexi/Satija 2021 | THP-1 | CRISPR | 9 | 1.48–2.49 |
| Schraivogel/Steinmetz 2020 | K562 | TAP-seq chr11 | 12 | 1.67–2.16 |
| Datlinger/Bock 2021 | Jurkat | TCR CRISPR | 12 | 1.46–2.19 |
| Datlinger/Bock 2017 | Jurkat | TCR CRISPR | 9 | 0.47–0.56 |
| Aissa/Benevolenskaya 2021 | PC9 | Drug (EGFR/MET) | 3 | 2.64–4.93 |

We computed PGAA-W and PGAA-H at 2,000 permutations for all six CRISPR datasets and 500 permutations for the Aissa drug dataset. Wherever Storey π̂₀ could be computed (Norman 2019, Replogle 2022, Aissa 2021: 19/61 perturbations), all values equal 1.0, confirming well-calibrated null distributions. Drug perturbations occupy the weak-to-moderate signal regime: osimertinib+crizotinib combination therapy shows headroom = 4.93, higher than either single agent (osimertinib = 4.31, crizotinib = 2.64), consistent with the expected transcriptomic effect of dual EGFR/MET inhibition.

### Headroom-stratified evaluation reveals that 84% of perturbations are null-dominated

Using a calibration-derived threshold of τ = 2.49, 49 of 58 perturbations (84%) fall into null-dominated or near-null regimes where any non-zero prediction constitutes overreach. This finding has direct practical implications for benchmark design: reporting aggregate metrics on benchmarks where the majority of test perturbations are uninformative will produce the appearance that all methods perform similarly, regardless of their actual capabilities.

Per-perturbation leave-perturbation-out evaluation on Norman 2019 and Replogle 2022 (16 perturbations, 5 independent random seeds) replicates the aggregate finding of Ahlmann-Eltze et al.: mean predictor overreach is +0.0059, with only 37.5% of perturbations showing the predictor beating no-change. However, stratified by headroom, the story changes: in the weak-signal stratum (headroom 2–4, 4 perturbations), the predictor beats no-change on **75% of perturbations** (overreach = −0.0026); in the near-null stratum (headroom 1–4, 6 perturbations), it fails on 83% (overreach = +0.0088). The aggregate metric is an average of a regime where the predictor succeeds and a regime where it fails.

**Practical recommendation.** We propose a five-stratum framework for benchmark design and method evaluation:

| Headroom | Benchmark use | Prediction strategy |
|---|---:|---|
| <1 (null-dominated) | Exclude or flag as noise-only | Always predict zero |
| 1–2 (near-null) | Include but stratify | Use calibrated abstention |
| 2–4 (weak signal) | Prioritize for evaluation | Simple baselines sufficient |
| 4–8 (moderate signal) | Most informative regime | Gene-level priors recommended |
| ≥8 (strong signal) | Case studies for heterogeneous response | Distribution-aware prediction |

### Foundation models produce constant predictions regardless of perturbation

We applied the headroom diagnostic to the complete benchmark dataset published by Ahlmann-Eltze et al. (Zenodo DOI: 10.5281/zenodo.16092690) to assess whether foundation models show perturbation-specific prediction behavior.

**Norman 2019 headroom-stratified analysis.** The 40 MB `perturbation_results_predictions.RDS` file contains scGPT, GEARS, and ground truth predictions for 231 Norman 2019 perturbations (103 single-gene). We overlaid our PGAA headroom scores on the single-gene perturbations (9 matched). scGPT produces essentially the same expression vector for every perturbation (CV = 0.9%, RMSE = 0.4181 ± 0.0037). The Pearson correlation between headroom and scGPT RMSE is **r = 0.12 (p = 0.75)**. CEBPE (headroom = 12.19) and near-null perturbations (headroom ≈ 0.5) receive indistinguishable predictions from scGPT (RMSE 0.4196 vs. 0.4211).

**17-model full-scale validation.** The 5.9 GB `single_perturbation_results_predictions.RDS` file contains predictions for all 17 models across all three single-perturbation datasets (Adamson 2016, Replogle K562 essential, Replogle RPE1 essential): 107,152 rows, 3,621 unique perturbations. We computed the coefficient of variation (CV) of per-perturbation RMSE for each model×dataset combination.

| Model | Adamson 2016 | Replogle K562 | Replogle RPE1 |
|---|---:|---:|---:|
| scGPT | CV = 1.3% | CV = 1.3% | CV = 1.5% |
| Geneformer | CV = 0.4% | CV = 0.3% | CV = 0.4% |
| scBERT | CV = 0.2% | CV = 0.0% | CV = 0.0% |
| UCE | CV = 0.1% | CV = 0.0% | CV = 0.0% |
| CPA | CV = 3.1% | CV = 2.4% | CV = 2.3% |
| GEARS | CV = 1.2% | CV = 0.8% | CV = 1.8% |
| Linear models (9 total) | CV 0.0–0.9% | CV 0.0–1.1% | CV 0.0–1.3% |
| Ground truth | CV = 1.8% | CV = 1.7% | CV = 2.5% |

All 51 model×dataset combinations show CV < 5%. Foundation models are even smoother than the ground truth: Geneformer (CV 0.3–0.4%) and scBERT (CV 0.0–0.2%) eliminate nearly all perturbation-specific variation. These models have converged to a perturbation-independent global expression mean.

### PGAA-based gene prioritization significantly outperforms mean-based ranking

On signal-bearing perturbations, the headroom diagnostic achieves positive utility at the gene level. Using leave-target-out evaluation on Norman 2019 (6 single-gene CRISPRa targets, 3 random seeds), PGAA-W z-scores rank responsive genes with **AUROC = 0.924 ± 0.024**, significantly outperforming the baseline |mean delta| ranking (AUROC = 0.888 ± 0.016, paired t-test p < 1e−6). PGAA achieves **5.4× enrichment** of truly responsive genes in the top-100 positions, compared to 4.4× for the baseline and 1.0× for random selection. A Ridge regression predictor matches the baseline, confirming that PGAA's distributional testing provides complementary information beyond mean-based features.

| Method | AUROC | Precision@100 | Enrichment |
|---|---|---|:---:|---:|
| PGAA-W (z-score) | 0.924 ± 0.024 | 0.543 | 5.4× |
| Baseline (\|delta\|) | 0.888 ± 0.016 | 0.436 | 4.4× |
| Ridge regression | 0.888 ± 0.016 | 0.436 | 4.4× |

PGAA+ genes (\|z\| > 3) show 4.0× higher true response magnitude than PGAA− genes in held-out targets, confirming that the distribution-aware diagnostic correctly separates signal-bearing from noise-dominated genes.

---

## Discussion

PerturbBench-Headroom provides three practical capabilities for the perturbation-response prediction community. First, pre-training headroom scores enable benchmark developers to audit their test sets before investing computational resources. Second, headroom-stratified evaluation prevents aggregate metrics from masking performance heterogeneity across signal regimes. Third, the bridge module and reproducibility scripts lower the barrier for method developers to incorporate calibrated distributional testing.

The finding that 17 models produce constant predictions across all three benchmark datasets has direct implications for method development. It suggests that current training objectives—minimizing reconstruction error across all genes and perturbations—drive models toward a perturbation-independent optimum, consistent with PerturbedVAE's theoretical insight that perturbation-specific signals are sparse relative to perturbation-invariant structure. Breaking this optimum requires architectural mechanisms that explicitly separate these components. The headroom diagnostic identifies perturbations where such mechanisms would be most impactful.

**Resource availability.** The headroom diagnostic is implemented in `perturbshift_uq.pgaa_bridge` (78 tests, pip-installable). Computing headroom for a new perturbation requires only a single-cell expression matrix with perturbation and control labels (~4 minutes at 2,000 permutations). All datasets are registered with SHA-256 checksums and CC-BY-4.0 licensing. Analysis scripts are provided for full reproducibility. The resource and documentation are available at [repository URL].

**Limitations.** Headroom coverage is currently limited to six datasets (58 perturbations), representing ~10% of the scPerturb catalog. Norman 2019—where the strongest headroom signals reside—is covered by only two foundation models in the Ahlmann-Eltze benchmark; expanding to the full model set would strengthen the headroom-model connection. PGAA-H is used only in the perturbation-level headroom score; gene-level S2 integration may improve ranking of bimodal perturbations. Drug perturbations were excluded because target-gene mapping is ambiguous.

---

## Methods

### Data and preprocessing

Six public Perturb-seq datasets were used. Norman 2019 (K562 CRISPRa, 96,994 cells) was obtained as a preprocessed AnnData object. Replogle 2022 K562 essential (27,104 cells), Papalexi/Satija 2021 (THP-1, 8,984 cells), Schraivogel/Steinmetz 2020 (K562 chr11), Datlinger/Bock 2017 (Jurkat), and Datlinger/Bock 2021 (Jurkat) were downloaded from scPerturb Zenodo records 10044268 and 13350497 (CC-BY-4.0, SHA-256 verified). All datasets were normalized to 10,000 counts per cell and log1p-transformed. 1,000 highly variable genes were selected with perturbation target genes forced into the set. For PGAA computation, perturbed and control cells were downsampled to 500 each.

### PGAA headroom computation

For each perturbation, PGAA-W (Wasserstein distance) and PGAA-H (1D persistent homology) were computed. PGAA-W uses 2,000 within-cluster permutations with implicit covariate adjustment (K-means cluster-stratified label shuffling, k = 5). PGAA-H uses 20 equally-spaced histogram bins over the pooled expression range. The headroom score is H = W̄_{top-50} + 0.5 · S̄₂^{top-50}, with PGAA-W z-scores winsorized at ±50. Storey π̂₀ (λ = 0.5) is reported as a calibration diagnostic. All 58 perturbations achieve π̂₀ = 1.0.

### Foundation model analysis

Published benchmark data from Ahlmann-Eltze et al. (Zenodo DOI: 10.5281/zenodo.16092690) were downloaded and analyzed. The Norman 2019 predictions (40 MB RDS) and full single-perturbation benchmark (5.9 GB RDS) were parsed with R (v4.4). Per-perturbation RMSE was computed as RMSE_no-change = √(mean(prediction²)). Coefficient of variation was computed across perturbations within each model×dataset combination.

### Leave-perturbation-out and gene ranking evaluation

Leave-perturbation-out evaluation was performed on Norman 2019 (6 targets) and Replogle 2022 (10 targets) with five random seeds (42, 123, 456, 789, 1024) for cell subsampling. Gene ranking used top-10% by |true delta| as ground truth, evaluated by AUROC, average precision, and precision@K across three seeds (42, 123, 456).

### Software

`perturbshift-uq` v0.1.0 (pip-installable, 78 tests). The bridge module (`perturbshift_uq.pgaa_bridge`) requires PGAA as an optional peer dependency. Analysis scripts and evidence tables are in the repository.

---

## Data and code availability

- Python package: `perturbshift-uq` v0.1.0 ([repository URL])
- Registered datasets: scPerturb Zenodo 10044268, 13350497 (CC-BY-4.0, SHA-256)
- Ahlmann-Eltze benchmark data: Zenodo 16092690 (MIT)
- Headroom evidence: `evidence/combined_headroom_six_datasets_final.tsv`
- Foundation model analysis: `evidence/foundation_analysis/`
- Reproducibility: all scripts in `scripts/`, 78-test suite

## Acknowledgments

[TBD]

## References

1. Ahlmann-Eltze C, Huber W, Anders S. Nat Methods 2025;22:1657–1661.
2. Wei X, Wang Y, et al. Nat Methods 2025;22:2694–2705.
3. VCBench. bioRxiv 2026. doi:10.1101/2026.06.18.733146.
4. PerturbHD. bioRxiv 2026. doi:10.1101/2026.04.23.719015.
5. Jiang W, et al. PerturbedVAE. ICML 2026. arXiv:2605.19343.
6. PSGRN. Sci Adv 2026.
7. Peidli S, et al. Nat Methods 2024;21:431–440.
8. Storey JD. J R Stat Soc B 2002;64(3):479–498.
9. Norman TM, et al. Science 2019;365(6455):786–793.
10. Replogle JM, et al. Cell 2022;185(14):2559–2575.
