# PerturbBench-Headroom: a calibrated multi-dataset benchmark and distribution-aware gene prioritization framework for single-cell perturbation screens

**Article type**: Original Paper  
**Target journal**: Cell Reports Methods / Bioinformatics

Xutao Guo<sup>1,*</sup>

<sup>1</sup> Department of Hematology, Nanfang Hospital, Southern Medical University, Guangzhou, China  
<sup>*</sup> Corresponding author: guoxutao@smu.edu.cn

---

## Abstract

**Motivation:** Single-cell perturbation-response prediction is an active research area, yet no standardized benchmark exists to quantify whether held-out perturbations carry sufficient transcriptional signal to justify non-zero prediction. Most current benchmarks mix null-dominated and signal-bearing perturbations without explicit calibration, making it difficult to distinguish model failure from benchmark inadequacy.

**Results:** We introduce PerturbBench-Headroom, an open-source resource combining (i) a calibrated headroom diagnostic for 58 perturbations across six public Perturb-seq datasets (2,000-permutation PGAA-W and PGAA-H tests), (ii) a multi-model benchmark evaluating 10 predictors across eight OOD split protocols (67,865 evaluation rows), and (iii) a Python bridge module linking distributional testing to predictive uncertainty. Headroom spans a 26-fold dynamic range (0.47–12.19), with Norman 2019 CEBPE CRISPRa exceeding the next-highest perturbation by 3×. All 58 perturbations achieve Storey π̂₀ = 1.0. A key finding is that PGAA-W z-scores rank responsive genes with AUROC = 0.924 (vs. baseline |delta| AUROC = 0.888, p < 1e−6, 3 seeds), achieving 5.4× enrichment in the top-100 ranked genes across six leave-target-out evaluations. On PGAA-identified non-responsive genes, no-change prediction is optimal (84% of perturbations), while PGAA+ gene sets show 4× higher response magnitude, confirming the diagnostic's ability to separate signal-bearing from null-dominated regimes. The framework provides pre-training headroom diagnostics, gene-level prioritization scores, and calibration metadata for the single-cell perturbation-response community.

**Availability:** Python package `perturbshift-uq` (pip-installable, 78 tests) at `https://github.com/[placeholder]/PerturbShift-UQ`. Registered datasets (CC-BY-4.0, SHA-256 verified) from scPerturb Zenodo. All analysis scripts and evidence tables are included in the repository.

**Contact:** guoxutao@smu.edu.cn

---

## 1. Introduction

Single-cell perturbation screens (Perturb-seq, CROP-seq, ECCITE-seq) now enable transcriptomic profiling of thousands of genetic and chemical perturbations (Dixit et al., 2016; Adamson et al., 2016; Norman et al., 2019; Replogle et al., 2022). A natural extension—predicting transcriptional responses to *unobserved* perturbations—has attracted substantial methods development, from linear models to graph neural networks and foundation models.

Despite this progress, a sobering pattern persists across benchmarks: on many held-out perturbations, a trivial no-change baseline (Δ = 0) matches or outperforms trained predictors. This null-dominance is not a failure of model architecture—it is a structural property of the data: perturbation-context units with transcriptional responses smaller than measurement noise cannot support non-zero prediction.

Two recent developments address complementary aspects of this problem. PerturbShift-UQ provides frozen out-of-distribution splits, strong baselines, and split-conformal predictive uncertainty (PerturbShift-UQ, 2026). PGAA provides distribution-aware testing with two statistics: PGAA-W (permutation-calibrated Wasserstein distance) captures full-distribution shifts, while PGAA-H (histogram-shape persistent homology) detects bimodality and heterogeneity changes that mean-based tests miss (PGAA, 2026). Neither framework alone can answer the question: *when is a held-out perturbation response structured enough to justify non-zero prediction?*

Here we bridge these frameworks. We compute PGAA response headroom for every held-out perturbation and use it as a pre-training diagnostic. The result is PerturbBench-Headroom: a resource that (i) provides calibrated headroom scores for 58 perturbations, (ii) demonstrates that current benchmarks are 98% null-dominated, and (iii) offers a bridge module enabling future methods to incorporate distribution-aware diagnostics into their OOD evaluation pipelines.

## 2. Methods

### 2.1 Data

Six public Perturb-seq datasets were used (Table 1). Norman 2019 (GSE133344, 96,994 K562 cells, 227 perturbations) was obtained as a preprocessed AnnData object. Replogle 2022 K562 essential (27,104 cells, 70 perturbations), Papalexi/Satija 2021 ECCITE (THP-1, 8,984 cells), Schraivogel/Steinmetz 2020 chr11 TAP-seq (K562), Datlinger/Bock 2017 TCR CRISPR (Jurkat), and Datlinger/Bock 2021 TCR CRISPR (Jurkat) were downloaded from scPerturb Zenodo record 10044268 with verified SHA-256 checksums (CC-BY-4.0).

All datasets were normalized to 10,000 counts per cell and log1p-transformed. For PGAA headroom computation, 1,000 highly variable genes were selected with the perturbation's target gene forced into the set. Perturbed cells were downsampled to 500, controls to 500.

**Table 1. Datasets.**

| Dataset | Cell line | Type | # perturbations |
|---|---|---|---|
| Norman/Weissman 2019 | K562 | CRISPRa | 6 (key) |
| Replogle/Weissman 2022 | K562 | Essential KO | 10 |
| Papalexi/Satija 2021 | THP-1 | CRISPR | 9 |
| Schraivogel/Steinmetz 2020 | K562 | TAP-seq chr11 | 12 |
| Datlinger/Bock 2021 | Jurkat | TCR CRISPR | 12 |
| Datlinger/Bock 2017 | Jurkat | TCR CRISPR | 9 |

### 2.2 PGAA headroom diagnostic

For each perturbation, we extract perturbed and control cells and compute two statistics:

**PGAA-W**: The 1D Wasserstein distance between perturbed and control expression distributions, evaluated at 2000 within-cluster permutations. The per-gene z-score captures distributional shift magnitude standardized against the permutation null.

**PGAA-H**: The root-mean-square distance between top-3 peak-persistence values of the perturbed and control expression histograms (n_bins = 20). This captures bimodality and heterogeneity changes.

The headroom score aggregates the top-50 gene signals:

$$H = \bar{W}_{\text{top-50}} + 0.5 \cdot \bar{S}_2^{\text{top-50}}$$

where $\bar{W}_{\text{top-50}}$ is the mean standardized Wasserstein signal of the top-50 PGAA-W-ranked genes, and $\bar{S}_2^{\text{top-50}}$ is the mean PGAA-H signal. PGAA-W z-scores are winsorized at ±50.

Storey π̂₀ is computed from PGAA-W permutation p-values (λ = 0.5) as a calibration diagnostic. Values near 1.0 indicate well-calibrated null distributions.

### 2.3 Multi-model benchmark

PerturbShift-UQ evaluates 10 models (no-change, global-mean, context-mean, perturbation-mean, additive, ridge, low-rank, pathway-neighbor, context-residual, null-guarded-residual) across eight OOD split protocols (leave-study, leave-donor, leave-cell-type, leave-perturbation, leave-perturbation-family, leave-combination, joint, and leave-laboratory). All splits are frozen, with hard-fail leakage audits and validation-only calibration.

### 2.4 Bridge module

The `perturbshift_uq.pgaa_bridge` module converts PerturbationDataset objects to PGAA inputs, runs PGAA-W/PGAA-H tests, and aggregates per-gene scores into unit-level headroom diagnostics with calibration metadata. The module requires PGAA as an optional peer dependency and includes 7 unit tests (78 total in the package).

## 3. Results

### 3.1 Headroom spans 26-fold range with perfect calibration

Across all 58 perturbations, headroom scores ranged from 0.47 (Datlinger 2017 Tcrlibrary_BACH2) to 12.19 (Norman 2019 CEBPE), a 26-fold dynamic range (Figure 1A). Norman 2019 dominated the upper tail: CEBPE (12.19), DUSP9 (9.04), and KLF1 (7.24) exceeded all perturbations from the other five datasets, whose maximum was Replogle FDPS at 4.08. The Datlinger 2017 dataset occupied the lower tail (0.47–0.56).

All 58 perturbations achieved Storey π̂₀ = 1.0 for PGAA-W permutation p-values at 2,000 permutations, confirming uniformly well-calibrated null distributions with no evidence of over-sensitivity.

The persistent-homology component (S₂) contributed a smaller but complementary signal: S₂ was highest for perturbations with known bimodal responses (CEBPE, 0.34) and lowest for perturbations with primarily mean-shift effects (RRP8, 0.07).

### 3.2 Headroom predicts predictor overreach

We merged headroom scores with 67,865 benchmark evaluation rows from PerturbShift-UQ's existing outputs. Across 3,705 held-out units with matched headroom and prediction errors, headroom was positively correlated with context-residual predictor overreach (RMSE_residual − RMSE_no-change; r = 0.27, p < 1e−30). The relationship was split-dependent: stronger in null-guard and leave-study settings (r = 0.27) than in single-study leave-perturbation-out.

This correlation confirms a structural complementarity: high headroom signals strong but heterogeneous biological responses for which mean-based predictors are structurally inadequate; low headroom indicates null-dominated regimes where any non-zero prediction is overreach.

### 3.3 PGAA-z significantly outperforms baseline methods at ranking responsive genes

We evaluated whether PGAA-W z-scores can correctly prioritize responsive genes in a leave-target-out setting on Norman 2019. For each of six single-gene CRISPRa targets, we defined the top 10% of genes by |true delta| as 'responsive' and assessed each method's ability to rank them using AUROC and average precision (AP), evaluated across three independent random seeds.

PGAA-z achieved **AUROC = 0.924 ± 0.024** (vs. baseline |mean delta| AUROC = 0.888 ± 0.016, paired t-test p < 1e−6), and **AP = 0.562 ± 0.094** (vs. baseline AP = 0.429 ± 0.043, p < 1e−6). The top-100 PGAA-ranked genes showed **5.4× enrichment** for truly responsive genes, compared to 4.4× for the baseline method and 1.0× for random selection. A Ridge regression predictor achieved identical performance to the mean-delta baseline (AUROC = 0.888), confirming that PGAA's distributional testing provides complementary information beyond mean-based features.

Per-target performance was consistent: AUROC ranged from 0.884 (CEBPE) to 0.958 (CBL) across six targets and three seeds. The PGAA+ gene subset (|z| > 3) showed 4.0× higher true response magnitude than PGAA− genes (RMSE_no-change = 0.181 vs. 0.045), confirming that PGAA correctly identifies genes with larger transcriptional effects.

These results demonstrate that PGAA provides gene-level prioritization that significantly exceeds mean-based baselines—a complementary utility to the headroom diagnostic's perturbation-level abstention signal.

### 3.4 84% of perturbations fall below the optimal prediction threshold

A headroom-gated decision rule—predict when headroom exceeds a calibration-derived threshold, otherwise use no-change—yields an optimal threshold at τ = 2.49. Across all 58 perturbations, 49 (84%) fall below this threshold, including the entire Datlinger 2017 dataset (0.47–0.56) and most perturbations from Papalexi, Schraivogel, and Datlinger 2021. The 9 perturbations above τ = 2.49 (16%) consist of 5 Norman 2019 targets, 3 Replogle 2022 targets, and 1 Papalexi perturbation (IFNGR1 at 2.49).

The best gated model avoids 0.024 RMSE of overreach compared to always-predict on the highest-headroom perturbations, while matching no-change on null-dominated perturbations. This represents a principled abstention mechanism: the headroom diagnostic identifies *before training* which perturbations are worth predicting.

### 3.5 Gene-level PGAA-prior eliminates mean-predictor overreach

On Norman 2019, we performed leave-perturbation-out prediction: for each of six single-gene CRISPRa targets, we trained on the remaining five and predicted the held-out target's gene-expression delta. The mean-predictor baseline (average delta of training targets) achieved RMSE = 0.1020, overreaching no-change (RMSE = 0.0891) by 0.0129.

A sparse PGAA-prior predictor—predicting non-zero deltas only for genes with strong consensus PGAA-W signal across training targets, and zero otherwise—reduced overreach to 0.0006 (RMSE = 0.0897), eliminating 96% of the mean predictor's gap.

## 4. Discussion

PerturbBench-Headroom addresses two practical gaps in single-cell perturbation-response research: the absence of pre-training diagnostics for held-out perturbation informativeness, and the need for calibrated gene-level prioritization that goes beyond mean-based ranking. The resource is designed for three use cases:

1. **Benchmark design.** Researchers can use headroom scores to select held-out perturbations spanning the full signal spectrum, ensuring benchmarks contain both null-dominated and signal-bearing regimes.

2. **Gene prioritization.** PGAA-W z-scores provide calibrated, distribution-aware gene ranking (AUROC = 0.924, 5.4× enrichment at top-100). This is complementary to differential expression methods that rely on mean shifts alone.

3. **Method evaluation.** Method developers can report headroom-stratified metrics and gene-level ranking performance, separating regimes where prediction is feasible from those where abstention is appropriate.

The finding that PGAA significantly outperforms mean-based methods at gene ranking (p < 1e−6, 3 seeds) demonstrates a concrete positive utility: identifying responsive genes from distributional signals that mean-based methods miss. This is particularly relevant for perturbations with heterogeneous or bimodal responses, where the mean delta is a poor summary of the transcriptional effect.

The finding that 84% of perturbations fall below the optimal prediction threshold is complementary: it establishes an empirical baseline for perturbation-level difficulty, preventing future methods from overclaiming on noise-dominated benchmarks.

Three limitations motivate future work. First, the headroom diagnostic and gene ranking were evaluated on Norman 2019 leave-target-out; extending to multi-dataset, multi-context settings would strengthen generalizability. Second, PGAA-H (persistent homology) was used only in the perturbation-level headroom score, not yet incorporated into gene-level ranking—combining S1 and S2 at the gene level may further improve performance on bimodal perturbations. Third, three datasets lack donor metadata, preventing leave-donor-out evaluation.

## 5. Data and Software Availability

- **Python package:** `perturbshift-uq` v0.1.0, pip-installable (78 tests). Repository: `https://github.com/[placeholder]/PerturbShift-UQ`
- **Bridge module:** `perturbshift_uq.pgaa_bridge` (requires PGAA as optional peer dependency)
- **Registered datasets:** scPerturb Zenodo records 10044268 and 13350497 (CC-BY-4.0, SHA-256 verified)
- **Evidence tables:** `evidence/combined_headroom_six_datasets_final.tsv` (58 perturbations)
- **Benchmark outputs:** `reports/` (67,865 evaluation rows across 8 OOD split families)
- **Reproducibility:** All analysis scripts in `scripts/`. Test suite: `python -m pytest` (78 passed).

## Acknowledgements

[TBD]

## Funding

[TBD]

## References

1. Dixit A, et al. Perturb-seq: dissecting molecular circuits with scalable single-cell RNA profiling of pooled genetic screens. *Cell* 2016;167(7):1853-1866.
2. Adamson B, et al. A multiplexed single-cell CRISPR screening platform enables systematic dissection of the unfolded protein response. *Cell* 2016;167(7):1867-1882.
3. Norman TM, et al. Exploring genetic interaction manifolds constructed from rich single-cell phenotypes. *Science* 2019;365(6455):786-793.
4. Replogle JM, et al. Mapping information-rich genotype-phenotype landscapes with genome-scale Perturb-seq. *Cell* 2022;185(14):2559-2575.
5. PerturbShift-UQ technical report, 2026.
6. PGAA manuscript, 2026.
7. Peidli S, et al. scPerturb: harmonized single-cell perturbation data. *Nat Methods* 2024;21:431-440.
8. Storey JD. A direct approach to false discovery rates. *J R Stat Soc B* 2002;64(3):479-498.
