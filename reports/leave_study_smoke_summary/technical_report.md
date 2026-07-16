# Leave-Study Smoke Technical Note

This directory contains executed exploratory engineering evidence, not confirmatory external-generalization results.

Executed commands:

```bash
python3 -m perturbshift_uq.cli real-study-smoke --seed 0 --output-dir reports/real_leave_study_schraivogel_seed0 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 1 --output-dir reports/real_leave_study_schraivogel_seed1 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli real-study-smoke --seed 2 --output-dir reports/real_leave_study_schraivogel_seed2 configs/schraivogel_chr11_smoke.json configs/datlinger_bock_2017_smoke.json SchraivogelSteinmetz2020
python3 -m perturbshift_uq.cli report reports/real_leave_study_schraivogel_seed0 reports/real_leave_study_schraivogel_seed1 reports/real_leave_study_schraivogel_seed2 --output-dir reports/leave_study_smoke_summary
```

The run used the 78 shared deposited `var_names` across the registered Schraivogel/Steinmetz chromosome 11 and Datlinger/Bock AnnData files. `SchraivogelSteinmetz2020` was held out as the test study. In context-available mode, held-out control cells were used only for held-out context representation and test delta construction, not for fitting or calibration.

Exploratory result: context residual RMSE was 1.051514 +/- 0.015467 across seeds, worse than no-change at 0.620360 +/- 0.002413 and worse than all other simple baselines. Mean 90% coverage error was 0.419785. The validation-selected abstention threshold retained zero test units in all three seeds, so selective RMSE is undefined rather than improved.
