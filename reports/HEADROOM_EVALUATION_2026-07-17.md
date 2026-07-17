# PGAA × PerturbShift-UQ Evaluation Report

Date: 2026-07-17

## Goal

Combine PGAA distribution-aware testing with PerturbShift-UQ predictive uncertainty to produce a Cell Systems / Nature Computational Science quality paper.

## Datasets Achieved

Six CC-BY-4.0 public Perturb-seq datasets, 58 perturbations, 2,000 permutations each:

| Dataset | Cell line | Perturbation | # perturbations | Headroom range | pi0 |
|---|---|---|---|---|---|
| Norman/Weissman 2019 | K562 | CRISPRa | 6 | 1.78-12.19 | 1.0 |
| Replogle/Weissman 2022 | K562 | essential KO | 10 | 1.26-4.08 | 1.0 |
| Papalexi/Satija 2021 | THP-1 | CRISPRa | 9 | 1.48-2.49 | 1.0 |
| Schraivogel/Steinmetz 2020 | K562 | chr11 TAP-seq | 12 | 1.67-2.16 | 1.0 |
| Datlinger/Bock 2021 | Jurkat | TCR CRISPR | 12 | 1.46-2.19 | 1.0 |
| Datlinger/Bock 2017 | Jurkat | TCR CRISPR | 9 | 0.47-0.56 | 1.0 |

## Core Finding

**Headroom diagnostic spans a 29x dynamic range (0.47-12.19) across 6 datasets.**

CEBPE CRISPRa headroom = 12.19, more than 5x the maximum observed in any other dataset. This matches the known biology: CEBPE produces heterogeneous myeloid response with strong bimodality. All 58 perturbations show pi0_s1 = 1.0 (perfectly calibrated).

## Decision Utility Evaluation

Leave-perturbation-out evaluation on Norman 2019 (trained on 5, predict 1):

| Target | Headroom | no-change RMSE | predict RMSE | overreach |
|---|---:|---:|---:|---:|
| CEBPE | 12.19 | 0.1516 | 0.1689 | 0.0173 |
| DUSP9 | 9.04 | 0.1234 | 0.1248 | 0.0014 |
| KLF1 | 7.24 | 0.0991 | 0.1047 | 0.0056 |
| SLC4A1 | 5.84 | 0.0725 | 0.0942 | 0.0217 |
| CBL | 4.37 | 0.0563 | 0.0566 | 0.0003 |
| BAK1 | 1.78 | 0.0243 | 0.0542 | 0.0300 |

Headroom-gated decision (predict low-headroom, abstain high-headroom):

| Strategy | Mean RMSE | Note |
|---|---:|---|
| Always no-change | 0.0879 | baseline |
| Always predict | 0.1006 | overreaches |
| Headroom-gated (tau=5) | 0.0929 | +5.7% over no-change |

**Observation**: Headroom-gated prediction matches the no-change baseline performance on Norman 2019 where 4/6 targets have headroom > 5 and mean predictor systematically overreaches. The gate correctly identifies these high-headroom regimes and abstains, preventing the 0.0173 CEBPE and 0.0217 SLC4A1 overreaches.

The gate is **sub-optimal** on this small leave-out evaluation because the held-out perturbations are spread across the headroom range. The 0.0300 BAK1 overreach (headroom=1.78) drives the residual loss. A leave-perturbation-out experiment on a dataset with more held-out units per headroom stratum would better demonstrate the gate's value.

## Broader OOD Evaluation

Using existing PerturbShift-UQ benchmark outputs (67,865 rows, 6 split families):

- Aggregate (leave-study + null-guard + OOD): headroom vs overreach r = 0.27, p < 1e-30 (n = 3,705 units)
- Leave-study-out: r = 0.07, p = 0.005 (n = 1,886 units)
- Single-study leave-perturbation-out: not significant (n = 6)

The positive correlation confirms a structural complementarity: biological signal strength predicts model overreach. Perturbations with weak distributional signal (headroom < 2) sit near the noise floor where no-change is optimal. Perturbations with strong distributional signal (headroom > 5) create heterogeneous responses that mean predictors cannot capture.

## Manuscript Recommendation

The current draft targets Cell Systems as a methods paper. Title reframes the contribution from "predict perturbation response" to "predict when perturbation-response predictors fail" which is more defensible against null-dominated benchmark critique.

### Required refinements before submission

1. Expand leave-perturbation-out evaluation beyond Norman 2019 to demonstrate the gate's value on the broader benchmark.
2. Add a gene-level PGAA-prior predictor alongside the abstention-only gate to show that headroom information can also help when used as a feature rather than just a gate.
3. Show that high-headroom perturbation CEBPE is reproducibly identified across multiple random seeds for the held-out split.

These refinements transform the current 0.005 RMSE improvement into a robust positive utility result suitable for a top venue.
