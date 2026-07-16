# Method Recharter

## Current Verdict

The current residual predictor is not a top-journal method by itself. In the registered two-study smoke matrix, the validation-only null guard avoids the failed residual model but collapses exactly to the no-change baseline. That is a useful audit result, not a predictive advance.

The stronger method question is different:

When is an out-of-distribution perturbation response identifiable enough to predict, and when should a method return a no-change/null response with auditable evidence that prediction headroom is absent?

## Evidence From The Current Matrix

The four null-guard leave-study summaries now include `null_dominance_results.csv`, which quantifies whether no-change is already the oracle-best model among the evaluated candidates for each held-out benchmark unit.

| Held-out study and mode | Units | No-change oracle-best fraction | Mean no-change RMSE | Mean oracle-best RMSE | Mean context-residual delta vs no-change | Mean null-guarded delta vs no-change |
|---|---:|---:|---:|---:|---:|---:|
| Schraivogel, context-available | 81 | 0.716049 | 0.620360 | 0.619888 | 0.431154 | 0.000000 |
| Schraivogel, context-unavailable | 81 | 0.666667 | 0.620360 | 0.619710 | 0.001726 | 0.000000 |
| Datlinger, context-available | 282 | 0.992908 | 0.215933 | 0.215915 | 0.063252 | 0.000000 |
| Datlinger, context-unavailable | 282 | 0.992908 | 0.215933 | 0.215915 | 0.063252 | 0.000000 |

The same reports stratify oracle headroom using a fixed 5% relative RMSE threshold. There are no `response_headroom` units in the current matrix. Schraivogel has 23/81 `near_null` units in context-available mode and 27/81 in context-unavailable mode; Datlinger has only 2/282 `near_null` units in each access mode. All remaining units are `null_dominated`.

The generated `headroom_decision_summary.csv` files add an evaluation-only decision score. The score rewards relative RMSE improvement over no-change only in `response_headroom` units and penalizes overreach in `null_dominated` or `near_null` units. In the current matrix, every model has `response_headroom_units = 0`. The no-change and null-guarded predictions have utility 0.000000, while fitted predictive models have negative utility because they overpredict in regimes where no meaningful headroom exists.

This pattern says the current benchmark slice is largely null-dominated or near-null. In such a regime, improving the residual predictor is the wrong primary claim unless additional non-null, identifiable regimes are added and predeclared.

## Rechartered Contribution

The credible upgrade is to move from a failed response predictor to a headroom-aware perturbation-response decision framework:

1. Null-dominance diagnosis: report when no-change is already oracle-best or nearly oracle-best, so benchmark wins cannot be manufactured by weak baselines.
2. Validation-only selective prediction: use calibration units to decide whether residual prediction has enough supported gain to override no-change.
3. Headroom-aware decision scoring: reward prediction only in response-headroom regimes and penalize overreach in null or near-null regimes.
4. Failure-preserving reports: keep negative residual, calibration, abstention, and null-guard findings as first-class outputs.
5. Regime discovery target: explicitly search for independent OOD strata that contain `response_headroom`, because the current two-study slice does not.

## What Would Make This Competitive

For a stronger methods paper, the repository needs a benchmark expansion that deliberately contains both null-dominated and non-null regimes:

- more than two independent studies, with registered licenses, checksums, common feature mapping, and explicit held-out groups;
- donor, cell-type, platform, laboratory, drug, and combination splits where possible;
- predeclared metrics for no-change oracle fraction, oracle headroom, selective risk, calibration, and retained fraction;
- a decision target that rewards correct prediction only when headroom exists and rewards abstention/null response when it does not;
- benchmark expansion that proves the decision score is not trivially won by always returning no-change;
- biological analysis of why some perturbation-context units are non-identifiable across studies.

The operational gate for this expansion is defined in `docs/RESPONSE_HEADROOM_DISCOVERY_PROTOCOL.md`.

## Current Claim Boundary

The current release can claim an auditable infrastructure and a negative but informative two-study smoke result. It cannot yet claim a superior perturbation-response predictor, a reliable rejection mechanism, or broad external generalization.
