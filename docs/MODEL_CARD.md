# Model Card: PerturbShift-UQ Context Residual Smoke Model

## Model Summary

The current primary model is a CPU scikit-learn implementation of:

```text
prediction = strong baseline + context-conditioned residual
```

The first-phase target is a gene-level, control-subtracted pseudobulk delta for perturbation-context units. The residual model uses a control-only context representation, perturbation encoding, a low-rank interaction module, a residual connection to the fitted baseline, and uncertainty estimates from ensemble and residual components.

An optional `TorchContextResidualModel` provides the same input/output contract with a compact trainable heteroscedastic network and `cpu`/`cuda`/`auto` device selection. It is exposed through the `gpu` extra (`pip install -e '.[gpu]'`); CUDA execution is not verified on the current host.

The configuration-driven CLI accepts `backend: "sklearn"` (default) or `backend: "torch"`; `configs/synthetic_torch_cpu_smoke.json` is an executed two-epoch CPU backend check.

## Intended Use

- Engineering smoke tests for registered single-cell perturbation AnnData files.
- Fair comparison against simple baselines under frozen perturbation-context splits.
- Auditing uncertainty calibration and validation-selected abstention behavior.

## Out-of-Scope Use

- Clinical, diagnostic, or treatment decision support.
- Claims of leave-study, leave-donor, leave-cell-type, cross-platform, cross-species, drug, or combination-perturbation generalization from the current smoke runs.
- Cell-level generative modeling, responder fraction prediction, pathway enrichment claims, or GRN-derived mechanistic interpretation.
- Any benchmark where test perturbation outcomes are used for preprocessing, calibration, threshold selection, model selection, or feature selection.

## Inputs

- Canonical `PerturbationDataset` expression matrix and observation metadata.
- Required metadata include control indicator, perturbation, context, replicate, study, donor, cell type, batch, dose, and time fields or audited constants.
- Optional GRN edge-list priors may be supplied only with explicit source provenance. They are aligned to the frozen model gene set, report mapped and unmapped edges, and act as soft output smoothing rather than regulatory ground truth.

## Outputs

- Predicted control-subtracted gene-level delta.
- Epistemic and residual uncertainty components.
- Split-conformal prediction intervals for configured nominal coverage.
- OOD score, risk-coverage table, selective-risk table, and validation-selected abstention threshold.
- Optional `null_guarded_residual` prediction that falls back to no-change when calibration does not support residual use at the test OOD score.

## Current Validation Status

The model has passed CPU unit and smoke tests on synthetic fixtures and bounded public-data smoke configurations. Public-data smoke runs have been executed for:

- `SchraivogelSteinmetz2020_TAP_SCREEN_chr11`
- `DatlingerBock2017_TCR_CRISPR`
- `PapalexiSatija2021_eccite_arrayed_RNA`
- `AissaBenevolenskaya2021_PC9_drug`
- `SciPlex3_A549_drug`

These are exploratory single-study leave-perturbation-out smoke runs, including the independently registered SciPlex3 A549 drug screen. They are not confirmatory external-generalization evidence. The clean-revision two-study null-guard leave-study matrix and the SciPlex3 held-study matrix did not beat no-change on mean RMSE, and the null-dominance summaries show little oracle headroom beyond no-change in the current bounded slice.

An optional TRRUST v2 human edge-list prior has also passed a provenance-tracked Papalexi/Satija CPU smoke. Retrieval used a documented mirror because the official host refused the connection; only two edges mapped to the 512-gene smoke set. The matched three-seed comparison is exploratory engineering evidence, not a biological GRN claim. A bounded two-study leave-cell-type-out smoke and a one-unit-per-seed PC9 drug-combination smoke have also run; both remain exploratory and metadata-limited.

## Known Results

The current public-data smoke results are negative for the main residual model versus the no-change baseline on RMSE. Validation-selected abstention retained all test units in the executed public-data smoke runs and did not reduce risk. See `reports/technical_report.md` and `reports/benchmark_report.md` for the machine-generated summaries.

## Limitations

- CPU scikit-learn backend only; GPU training is not validated.
- GRN support is limited to optional soft output smoothing. The current real-data check is sparse (2 mapped edges), and no mechanistic interpretation or general biological benefit is claimed.
- No broad confirmatory leave-study, leave-donor, leave-cell-type, drug, or combination benchmark has been completed. The repository contains only bounded exploratory leave-study/cell-type and one-unit drug-combination smokes.
- The current context encoder is a compact control pseudobulk representation, not a full cellular distribution model.
- Calibration has been smoke-tested, but broader domain-aware conformal validation remains pending.
- The null guard has been exercised on the bounded two-study smoke matrix, where it exactly matched no-change and did not demonstrate reliable improvement or rejection.

## Ethical and Scientific Use Constraints

Negative results must be retained. Frozen test splits must not be changed to improve apparent performance. Any excluded dataset must be documented with the reason. Reports must distinguish actual runs, exploratory results, confirmatory results, planned work, and limitations.
