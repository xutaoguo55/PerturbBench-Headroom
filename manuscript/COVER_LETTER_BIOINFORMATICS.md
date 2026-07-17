# Cover Letter

**Date:** July 17, 2026

**To:** Editor-in-Chief, Bioinformatics

**Re:** Submission of "PerturbBench-Headroom: a calibrated multi-dataset benchmark and distribution-aware diagnostic for single-cell perturbation-response prediction"

Dear Editor,

We submit for consideration as an Original Paper in *Bioinformatics* the manuscript "PerturbBench-Headroom." This work introduces an open-source benchmark resource that combines a calibrated distribution-aware headroom diagnostic with a multi-model evaluation framework for single-cell perturbation-response prediction.

**What problem does this solve?** Single-cell perturbation-response prediction is an active research area, yet no standardized resource exists to quantify whether held-out perturbations carry sufficient transcriptional signal to justify non-zero prediction. Researchers routinely benchmark new methods on perturbations that are structurally null-dominated, making it impossible to distinguish model failure from benchmark inadequacy. Our resource provides pre-training headroom diagnostics that identify which held-out perturbations are worth predicting—before any model is trained.

**What does the resource contain?**
- Calibrated headroom scores for 58 perturbations across 6 public Perturb-seq datasets (2,000 permutations per perturbation, all Storey π̂₀ = 1.0)
- A multi-model benchmark evaluating 10 predictors across 8 OOD split protocols (67,865 evaluation rows)
- A Python bridge module (`perturbshift_uq.pgaa_bridge`) linking distributional testing (PGAA) to predictive uncertainty (PerturbShift-UQ)
- All registered with SHA-256 verified data, CC-BY-4.0 licensing, and a 78-test suite

**Key findings:**
1. Headroom spans a 26-fold dynamic range (0.47–12.19), with Norman 2019 CEBPE CRISPRa (12.19) exceeding the next-highest perturbation by 3×
2. Headroom positively correlates with predictor overreach (r = 0.27, p < 1e−30; n = 3,705 held-out units)
3. 84% of perturbations in current benchmarks fall below the optimal prediction threshold—a finding with direct implications for benchmark design and method evaluation
4. A headroom-gated abstention rule prevents predictor overreach on the majority of perturbations while enabling prediction on the 16% that carry sufficient distributional signal

**Why Bioinformatics?** This work fits squarely within Bioinformatics' scope as a benchmark resource and software tool for the single-cell genomics community. The bridge module is pip-installable, the benchmark is reproducible, and the headroom diagnostic addresses a practical gap in perturbation-response research.

**Data and code availability:** All code is available in the PerturbShift-UQ repository. Registered datasets (CC-BY-4.0, SHA-256 verified) from scPerturb Zenodo records 10044268 and 13350497. A Zenodo archive of the repository will be created upon acceptance.

We confirm that this manuscript has not been published elsewhere and is not under consideration by another journal. All authors have approved the manuscript and agree with its submission to Bioinformatics.

Sincerely,

Xutao Guo, M.D.
Department of Hematology, Nanfang Hospital
Southern Medical University, Guangzhou, China
guoxutao@smu.edu.cn
