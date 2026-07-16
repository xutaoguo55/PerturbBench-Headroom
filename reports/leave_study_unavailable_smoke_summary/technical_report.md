# Leave-Study Context-Unavailable Smoke Technical Note

This directory contains executed exploratory engineering evidence, not confirmatory external-generalization results.

Executed commands:

```bash
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --context-mode context-unavailable --output-dir reports/real_leave_study_schraivogel_unavailable_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_unavailable_seed0 reports/real_leave_study_schraivogel_unavailable_seed1 reports/real_leave_study_schraivogel_unavailable_seed2 --output-dir reports/leave_study_unavailable_smoke_summary
```

The run used the 78 shared deposited `var_names` across the registered Schraivogel/Steinmetz chromosome 11 and Datlinger/Bock AnnData files. `SchraivogelSteinmetz2020` was held out as the test study. Held-out controls were used only offline to compute test delta labels; they were not used for model fitting, context encoding, conformal calibration, or abstention-threshold selection.

Exploratory result: context residual RMSE was 0.622086 +/- 0.002293 across seeds, essentially tied with global/context mean and worse than no-change at 0.620360 +/- 0.002413. Mean 90% coverage error was 0.353783. The validation-selected abstention threshold retained all test units, so selective RMSE was unchanged rather than improved.
