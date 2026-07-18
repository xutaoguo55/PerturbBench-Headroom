# Cover Letter

**Date:** July 18, 2026

**To:** Editor, Cell Reports Methods

**Re:** Submission of "PerturbBench-Headroom: a calibrated pre-training diagnostic and benchmark resource for single-cell perturbation-response prediction"

Dear Editor,

We submit for consideration as a Resource article in Cell Reports Methods the manuscript "PerturbBench-Headroom." This work provides a calibrated, permutation-based diagnostic that quantifies perturbation response strength before model training, addressing a practical gap in the rapidly growing field of single-cell perturbation-response prediction.

**What problem does it solve?** Developers of perturbation-response prediction methods currently lack a standardized way to assess whether their held-out test perturbations carry sufficient transcriptional signal to support meaningful evaluation. As a result, aggregate benchmark metrics often mask substantial performance heterogeneity—a problem recently documented by multiple independent studies but left unexplained.

**What does the resource provide?**

1. A **headroom diagnostic** (PGAA-W Wasserstein + PGAA-H persistent homology, 2,000 permutations, Storey π̂₀ = 1.0 for all 58 evaluated perturbations) that quantifies perturbation response strength across a 26-fold range (0.47–12.19)

2. A **multi-model benchmark** evaluating 17 predictors (including scGPT, Geneformer, scBERT, UCE, CPA, and GEARS) across six public Perturb-seq datasets

3. A **Python bridge module** (78 tests, pip-installable) that makes the diagnostic immediately usable in any single-cell prediction pipeline

**Key findings:**

- 84% of benchmark perturbations are null-dominated—no predictor benefits from non-zero prediction for these test cases
- Headroom-stratified evaluation reveals that the weak-signal stratum (headroom 2–4) is where models can differentiate (75% beat rate vs. 17% in near-null)
- All 17 models produce essentially constant predictions across 51 model×dataset combinations (median CV = 0.4%), explaining why foundation models do not outperform simple baselines
- PGAA-based gene prioritization achieves AUROC = 0.924 (p < 1e−6, 5.4× enrichment) on signal-bearing perturbations

**Data and code availability.** All code is available in the PerturbShift-UQ repository (78-test suite, ruff/mypy clean). Datasets are from scPerturb Zenodo (CC-BY-4.0, SHA-256 verified). Analysis of foundation models uses published benchmark data (Zenodo 16092690).

We confirm this manuscript has not been published elsewhere and is not under consideration by another journal. All authors have approved the manuscript.

Sincerely,

Xutao Guo, M.D.
Department of Hematology, Nanfang Hospital
Southern Medical University, Guangzhou, China
guoxutao@smu.edu.cn
