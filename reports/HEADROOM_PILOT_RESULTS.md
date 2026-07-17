# PGAA Headroom Pilot Results

Date: 2026-07-17

## What was done

1. Built `src/perturbshift_uq/pgaa_bridge.py` to run PGAA-W/PGAA-H on PerturbShift-UQ PerturbationDataset objects.
2. Added unit tests in `tests/test_pgaa_bridge.py` (7 passed; full suite 78 passed).
3. Computed PGAA headroom for all non-control perturbations in four registered datasets:
   - Papalexi/Satija 2021 ECCITE (9 perturbations)
   - Schraivogel/Steinmetz 2020 chr11 TAP-seq (12 perturbations)
   - Datlinger/Bock 2017 TCR CRISPR (9 perturbations)
   - Datlinger/Bock 2021 TCR CRISPR (12 perturbations)
   - Pilot uses 200 permutations for speed; final manuscript should use 2000.
4. Merged headroom scores with all existing PerturbShift-UQ benchmark outputs (single-study, leave-study, null-guard, capacity, etc.).
5. Evaluated correlation between PGAA headroom and prediction overreach.
6. Drafted manuscript skeleton and initial full draft in `manuscript/`.

## Key findings

### 1. PGAA headroom varies across datasets and perturbations

| dataset | headroom range | interpretation |
|---|---|---|
| Papalexi 2021 | 1.48 – 2.49 | moderate-to-strong distributional signal |
| Schraivogel 2020 | 1.67 – 2.16 | moderate Wasserstein signal, weak S2 signal |
| Datlinger 2017 | 0.47 – 0.56 | weak signal, null-dominated |
| Datlinger 2021 | 1.46 – 2.19 | moderate signal |

### 2. Headroom vs overreach is split-dependent

We measured overreach as RMSE(context_residual) - RMSE(no_change).

- Aggregated null-guard / leave-study / OOD outputs (n = 3,705 units): **r = 0.27, p < 1e-30**
- Leave-study-out only (n = 1,886 units): **r = 0.07, p = 0.005**
- Single-study leave-perturbation-out (n = 6 units): not estimable (too few)

The positive correlation means that higher headroom tends to coincide with greater overreach of the mean-based predictor, but the effect size is modest and depends on the OOD split family.

### 3. Headroom-aware abstention has limited utility on current data

Because the benchmark is largely null-dominated, a simple high-abstain gate can match but not substantially beat the no-change baseline. The value of the diagnostic is currently **risk identification**, not risk reduction.

## Interpretation and next steps

The framework is technically sound and the bridge is validated. The limiting factor for a strong methods paper is the **absence of held-out units with genuine response headroom** in the current benchmark slice. To move from a diagnostic paper to a methods paper with positive utility claims, we recommend:

1. **Recompute headroom with 2,000 permutations** and report PGAA-H calibration (pi0-hat) for every perturbation.
2. **Register and benchmark Norman 2019 K562 CRISPRa** and **Replogle 2022 K562 GWPS**:
   - Norman 2019 is where PGAA-H showed its strongest known signal (ELANE ranking).
   - Replogle 2022 is a genome-wide screen with many perturbations, increasing the chance of response-headroom regimes.
3. **Use leave-study-out as the primary evaluation**, because it provides more held-out perturbations per dataset and the headroom-overreach correlation is cleaner than in null-guard summaries.
4. **Build a distribution-aware predictor** that uses PGAA signals as gene-level priors, rather than only as an abstention signal. This directly addresses the high-headroom regime where mean prediction fails.
5. **Finalize manuscript** around the skeleton in `docs/PGAA_HEADROOM_MANUSCRIPT_SKELETON.md` once Norman/Replogle evidence is added.

## Deliverables

### Core code
- `src/perturbshift_uq/pgaa_bridge.py`
- `tests/test_pgaa_bridge.py`
- `pyproject.toml` unchanged (PGAA remains optional peer dependency)

### Analysis scripts
- `scripts/batch_pgaa_headroom.py`
- `scripts/merge_headroom_all_benchmarks.py`
- `scripts/evaluate_headroom_gated_decisions.py`
- `scripts/analyze_headroom_vs_error.py`
- `scripts/headroom_threshold_sweep.py`
- `scripts/stratified_headroom_correlation.py`
- `scripts/demo_pgaa_bridge.py`

### Evidence tables
- `evidence/papalexi_headroom_quick.tsv`
- `evidence/schraivogel_headroom_quick.tsv`
- `evidence/datlinger2017_headroom_quick.tsv`
- `evidence/datlinger2021_headroom_quick.tsv`
- `evidence/combined_headroom_four_datasets.tsv`

### Manuscript
- `docs/PGAA_HEADROOM_MANUSCRIPT_SKELETON.md`
- `manuscript/HEADROOM_MANUSCRIPT_DRAFT.md`
- `reports/HEADROOM_PILOT_RESULTS.md` (this file)

## Quality checks

- `python3 -m pytest -q`: 78 passed
- `python3 -m ruff check src tests scripts/*.py`: All checks passed
- `python3 -m mypy src`: Success
